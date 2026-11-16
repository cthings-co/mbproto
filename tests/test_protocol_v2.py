import unittest
from mbproto.mb_protocol_iface import MBProto
from mbproto import mb_protocol_pb2 as protocol
from crccheck.crc import Crc16Dds110


class ProtocolVersionTests(unittest.TestCase):
    def test_network_reset_uses_v2_empty_frame_and_valid_crc(self):
        codec = MBProto()
        frame = codec.create_network_reset()
        self.assertEqual(Crc16Dds110.calc(frame[:-2]), int.from_bytes(frame[-2:], 'big'))
        ok, error, message = codec.decode_response(frame)
        self.assertTrue(ok, error)
        self.assertEqual(message.header, 0x47)
        self.assertEqual(message.version, 2)
        self.assertEqual(message.cmd, protocol.CMD_NETWORK_RESET)
        self.assertEqual(message.payload.payload_cmd_frame.WhichOneof('cmd_frame'), 'empty_frame')

    def test_legacy_commands_remain_selectable_as_v1(self):
        codec = MBProto(protocol_version=1)
        for encode in (codec.create_device_reset, codec.create_diagnostics):
            ok, error, message = codec.decode_response(encode())
            self.assertTrue(ok, error)
            self.assertEqual(message.version, 1)
        with self.assertRaises(ValueError):
            codec.create_network_reset()

    def test_new_command_id_is_additive(self):
        self.assertEqual(protocol.CMD_MODBUS_PERIODICAL, 7)
        self.assertEqual(protocol.CMD_NETWORK_RESET, 8)
        for version in (0, 3, None):
            with self.assertRaises(ValueError):
                MBProto(protocol_version=version)
