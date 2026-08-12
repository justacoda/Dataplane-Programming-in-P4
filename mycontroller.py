#!/usr/bin/env python3
import argparse
import os
import sys
from time import sleep

import grpc

# Import P4Runtime lib from parent utils dir
# Probably there's a better way of doing this.
sys.path.append(
    os.path.join('/home/p4/tutorials/utils/'))
import p4runtime_lib.bmv2
import p4runtime_lib.helper
from p4runtime_lib.switch import ShutdownAllSwitchConnections

def printGrpcError(e):
    print("gRPC Error:", e.details(), end=' ')
    status_code = e.code()
    print("(%s)" % status_code.name, end=' ')
    traceback = sys.exc_info()[2]
    print("[%s:%d]" % (traceback.tb_frame.f_code.co_filename, traceback.tb_lineno))

def writeAllForwardingRules(p4info_helper, sw_list):
    s1, s2, s3, s4 = sw_list

    # hosts
    h1_ip = "10.0.1.1"
    h2_ip = "10.0.2.2"
    h3_ip = "10.0.3.3"
    h4_ip = "10.0.4.4"

    h1_mac = "08:00:00:00:01:11"
    h2_mac = "08:00:00:00:02:22"
    h3_mac = "08:00:00:00:03:33"
    h4_mac = "08:00:00:00:04:44"

    gw1_mac = "08:00:00:00:01:00" 
    gw2_mac = "08:00:00:00:02:00"
    gw3_mac = "08:00:00:00:03:00" 
    gw4_mac = "08:00:00:00:04:00" 

    # exact rules
    # s1
    s1.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h1_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": h1_mac, "port": 1}))

    s1.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h2_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": h2_mac, "port": 2}))

    s1.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h3_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw3_mac, "port": 3}))

    s1.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h4_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw4_mac, "port": 4}))

    # s2
    s2.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h3_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": h3_mac, "port": 1}))

    s2.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h4_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": h4_mac, "port": 2}))

    s2.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h1_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw3_mac, "port": 4}))

    s2.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h2_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw4_mac, "port": 3}))

    # s3
    s3.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h1_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw1_mac, "port": 1}))

    s3.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h2_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw1_mac, "port": 1}))

    s3.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h3_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw2_mac, "port": 2}))

    s3.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h4_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw2_mac, "port": 2}))

    # s4
    s4.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h1_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw1_mac, "port": 2}))

    s4.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h2_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw1_mac, "port": 2}))

    s4.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h3_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw2_mac, "port": 1}))

    s4.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_exact",
        match_fields={"hdr.ipv4.dstAddr": h4_ip},
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw2_mac, "port": 1}))

    # ecmp rules
    #s1
    s1.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_ecmp",
        match_fields={
            "hdr.ipv4.dstAddr": h4_ip,
            "meta.ecmp_hash": 0
        },
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw3_mac, "port": 3}))

    s1.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_ecmp",
        match_fields={
            "hdr.ipv4.dstAddr": h4_ip,
            "meta.ecmp_hash": 1
        },
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw4_mac, "port": 4}))

    s2.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_ecmp",
        match_fields={
            "hdr.ipv4.dstAddr": h1_ip,
            "meta.ecmp_hash": 0
        },
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw3_mac, "port": 4}))

    s2.WriteTableEntry(p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_ecmp",
        match_fields={
            "hdr.ipv4.dstAddr": h1_ip,
            "meta.ecmp_hash": 1
        },
        action_name="MyIngress.ipv4_forward",
        action_params={"dstAddr": gw4_mac, "port": 3}))

    print("Installed all exact and ECMP forwarding rules.")

def main(p4info_file_path, bmv2_file_path):
    # Instantiate a P4Runtime helper from the p4info file
    p4info_helper = p4runtime_lib.helper.P4InfoHelper(p4info_file_path)

    try:
        # Create a switch connection object for s1 and s2;
        # this is backed by a P4Runtime gRPC connection.
        # Also, dump all P4Runtime messages sent to switch to given txt files.
        s1 = p4runtime_lib.bmv2.Bmv2SwitchConnection(
            name='s1',
            address='127.0.0.1:50051',
            device_id=0,
            proto_dump_file='logs/s1-p4runtime-requests.txt')
        s2 = p4runtime_lib.bmv2.Bmv2SwitchConnection(
            name='s2',
            address='127.0.0.1:50052',
            device_id=1,
            proto_dump_file='logs/s2-p4runtime-requests.txt')

        s3 = p4runtime_lib.bmv2.Bmv2SwitchConnection(
            name='s3',
            address='127.0.0.1:50053',
            device_id=2,
            proto_dump_file='logs/s3-p4runtime-requests.txt')

        s4 = p4runtime_lib.bmv2.Bmv2SwitchConnection(
            name='s4',
            address='127.0.0.1:50054',
            device_id=3,
            proto_dump_file='logs/s4-p4runtime-requests.txt')

        # Send master arbitration update message to establish this controller as
        # master (required by P4Runtime before performing any other write operation)
        s1.MasterArbitrationUpdate()
        s2.MasterArbitrationUpdate()
        s3.MasterArbitrationUpdate()
        s4.MasterArbitrationUpdate()

        # Install the P4 program on the switches
        s1.SetForwardingPipelineConfig(p4info=p4info_helper.p4info,
                                       bmv2_json_file_path=bmv2_file_path)
        print("Installed P4 Program using SetForwardingPipelineConfig on s1")
        s2.SetForwardingPipelineConfig(p4info=p4info_helper.p4info,
                                       bmv2_json_file_path=bmv2_file_path)
        print("Installed P4 Program using SetForwardingPipelineConfig on s2")
        s3.SetForwardingPipelineConfig(p4info=p4info_helper.p4info,
                                       bmv2_json_file_path=bmv2_file_path)
        print("Installed P4 Program using SetForwardingPipelineConfig on s3")

        s4.SetForwardingPipelineConfig(p4info=p4info_helper.p4info,
                                       bmv2_json_file_path=bmv2_file_path)
        print("Installed P4 Program using SetForwardingPipelineConfig on s4")

        sw_list = [s1, s2, s3, s4]
        writeAllForwardingRules(p4info_helper, sw_list)

    except KeyboardInterrupt:
        print(" Shutting down.")
    except grpc.RpcError as e:
        printGrpcError(e)

    ShutdownAllSwitchConnections()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='P4Runtime Controller')
    parser.add_argument('--p4info', help='p4info proto in text format from p4c',
                        type=str, action="store", required=False,
                        default='./build/ecmp.p4.p4info.txt')
    parser.add_argument('--bmv2-json', help='BMv2 JSON file from p4c',
                        type=str, action="store", required=False,
                        default='./build/ecmp.json')
    args = parser.parse_args()

    if not os.path.exists(args.p4info):
        parser.print_help()
        print("\np4info file not found: %s\nHave you run 'make'?" % args.p4info)
        parser.exit(1)
    if not os.path.exists(args.bmv2_json):
        parser.print_help()
        print("\nBMv2 JSON file not found: %s\nHave you run 'make'?" % args.bmv2_json)
        parser.exit(1)
    main(args.p4info, args.bmv2_json)