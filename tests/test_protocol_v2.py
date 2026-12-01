import json
import unittest
from mbproto.mb_protocol_iface import MBProto
from mbproto import mb_protocol_answers_pb2 as answers, mb_protocol_pb2 as protocol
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

    def test_prints_received_frame_type_for_commands_and_replies(self):
        for version in (1, 2):
            codec = MBProto(protocol_version=version)
            with self.assertLogs(level="INFO") as logs:
                codec.print_decoded_msg(codec.create_diagnostics())
            self.assertIn('payload_cmd_frame', json.loads(logs.records[-1].msg)['payload'])
            for cmd in (protocol.CMD_DIAGNOSTICS, protocol.CMD_MODBUS_ONE_SHOT,
                        protocol.CMD_MODBUS_PERIODICAL):
                for ack in (answers.ACKNOWLADGE_ACK, answers.ACKNOWLADGE_NACK):
                    with self.subTest(version=version, cmd=cmd, ack=ack):
                        msg = protocol.MbMessage(header=0x47, version=version, cmd=cmd)
                        msg.payload.payload_answer_frame.ack_frame.acknowladge = ack
                        with self.assertLogs(level="INFO") as logs:
                            codec.print_decoded_msg(codec._add_crc(msg.SerializeToString()))
                        payload = json.loads(logs.records[-1].msg)['payload']['payload_answer_frame']
                        self.assertEqual(list(payload), ['ack_frame'])

    def test_new_command_id_is_additive(self):
        self.assertEqual(protocol.CMD_MODBUS_PERIODICAL, 7)
        self.assertEqual(protocol.CMD_NETWORK_RESET, 8)
        for version in (0, 4, None):
            with self.assertRaises(ValueError):
                MBProto(protocol_version=version)

    def test_one_shot_request_ids(self):
        codec = MBProto(protocol_version=3)
        codec.target_port = 1
        frame = bytes.fromhex("010300000001840a")
        for value in (1, (1 << 64) - 1, None):
            encoded = codec.create_modbus_oneshot(frame, request_id=value)
            valid, _, message = codec.decode_response(encoded)
            self.assertTrue(valid)
            self.assertEqual(message.version, 3)
            self.assertGreater(message.request_id, 0)
            if value is not None:
                self.assertEqual(message.request_id, value)
            self.assertEqual(message.payload.payload_cmd_frame.modbus_one_shot_frame.modbus_frame, frame)
        for value in (0, -1, 1 << 64, True, 1.5):
            with self.assertRaises(ValueError):
                codec.create_modbus_oneshot(frame, request_id=value)
        for v in (1, 2):
            legacy = MBProto(protocol_version=v)
            legacy.target_port = 1
            with self.assertRaises(ValueError):
                legacy.create_modbus_oneshot(frame, request_id=1)
            self.assertEqual(legacy.decode_response(legacy.create_modbus_oneshot(frame))[2].request_id, 0)
