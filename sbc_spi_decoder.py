# sbc_spi_decoder.py
#   This file decodes SPI messages from the NXP SBC, captured from the Saleae analyzer.

# Input:
#   1   <spi_sbc_log>       (should be a csv file)
# 

# Output:
#  The following is printed for each "result" row (event):
#   start_time
#   interval time - time since the last result event
#   raw mosi value, in hex
#   raw miso value, in hex
#   read or write indicator
#   main or fail-safe indicator
#   register number
#   register name
#   decoded miso/mosi, depending on operation and register
#
#
#   To simplify the output processing the register decoding logic is organized into
#   a table, indexed by register number.
#
################################################################################
#23456789 123456789 123456789 123456789 123456789 123456789 123456789 1234567890

################################################################################
#   Imported Libraries
################################################################################

import sys

import pandas as pd

from datetime import datetime

################################################################################
#   Global Constants
################################################################################

# Establish some constants used below.
#-------------------------------------------------------------------------------
# Revision information:
#       Rev             Contents/changes
#       1.0.0           Initial revision, with most registers currently used decoded.
#                       Missing decoding:
#                               Regs 6, 17, 18, 
#                                       40 (decoding not useful)
#                                       41 (decoding not useful)
#
#       1.1.0           Input file and output file are given here in the code.
#       1.2.0           Input and output file names are passed in argv.
#                       Use of LDT and AFTER_WAKEUP registers have changed.  Now
#                       just report the value of register.
#                       However, LDT3 is used for tracing :)
#-------------------------------------------------------------------------------
SBC_SPI_DECODER_NAME    = "SBC SPI Decoder"
SBC_SPI_DECODER_VER     = "1.2.0"
REG_NAME_LEN = 22

################################################################################
#   Global Data
################################################################################
#Ge_CsvInFileName_str = "C:\ONE\GitKraken\SBC_SPI_Decoder\TestData\sbc_spi_log_AppRunWithoutSBCJumperOn.csv"
#Ge_CsvInFileName_str = "C:\ONE\GitKraken\SBC_SPI_Decoder\TestData\sbc_spi_log_20250709_2.csv"
#Ge_CsvInFileName_str = "C:\ONE\GitKraken\SBC_SPI_Decoder\sbc_spi_log__NoDebugJumper__ResetEvery49Secs.csv"

#Ge_OutputFile_str = "sbc_spi_log_decoded.txt"

not_imp_yet = [ 0, [], [] ]

#---------------------------------------------------------------------------------------
#   Main Register Table (python list)
#       Each row contains the following elements:
#           <register name>, <read decoding info>, <write decoding info>
#           where:
#               -) register name, as a string.
#               -) read decoding info
#               -) write decoding info
#           
#---------------------------------------------------------------------------------------
RegTab =\
    [  
#          123456789 123456789 1234567890
#         "-----------^----------"
        [ "------NOT_USED(0)-----", not_imp_yet, not_imp_yet ],      # 0
#...............................................................................
        [ "-------INIT_VREG------", 
            [
                7,
                [ "ICCA_LIM={:1s}", ", TCCA_LIM_OFF={:1s}", ", IPFF_DIS={:1s}", 
                    ", VCAN_OV_MON={:1s}", ", TAUX_LIM_OFF={:1s}", ", VAUX_TRK_EN={:1s}", 
                    ", BAT_FAIL={:1s}" ],
                [ [8, 9], [9, 10], [10, 11], [11, 12], [13, 14], [14, 15], [15, 16] ]
            ], 
            [
                7,
                [ "ICCA_LIM={:1s}", ", TCCA_LIM_OFF={:1s}", ", IPFF_DIS={:1s}", 
                    ", VCAN_OV_MON={:1s}", ", TAUX_LIM_OFF={:1s}", ", VAUX_TRK_EN={:1s}", 
                    ", BAT_FAIL={:1s}" ],
                [ [8, 9], [9, 10], [10, 11], [11, 12], [13, 14], [14, 15], [15, 16] ]
            ] ],      # 1
#...............................................................................
        [ "-------INIT_WU1-------", 
            [
                4,
                [ "WU_IO0_1:0={:2s}", ", WU_IO2_1:0={:2s}", ", WU_IO3_1:0={:2s}", ", WU_IO4_1:0={:2s}" ],
                [ [8, 10], [10, 12], [12, 14], [14, 16] ]
            ], 
            [
                4,
                [ "WU_IO0_1:0={:2s}", ", WU_IO2_1:0={:2s}", ", WU_IO3_1:0={:2s}", ", WU_IO4_1:0={:2s}" ],
                [ [8, 10], [10, 12], [12, 14], [14, 16] ]
            ] ],      # 2
#...............................................................................
        [ "-------INIT_WU2-------", 
            [
                3,
                [ "WU_IO5_1:0={:2s}", ", CAN_DIS_CFG={:1s}", ", CAN_WU_TO={:1s}"], 
                [ [8, 10], [10, 11], [11, 12] ]
            ], 
            [
                3,
                [ "WU_IO5_1:0={:2s}", ", CAN_DIS_CFG={:1s}", ", CAN_WU_TO={:1s}"], 
                [ [8, 10], [10, 11], [11, 12] ]
            ] ],      # 3
#...............................................................................
        [ "-------INIT_INT-------", 
                [
                        7,
                        [ "INT_DURATION={:1s}", ", INT_INH_ALL={:1s}", ", INT_INH_VSNS={:1s}", ", INT_INH_VPRE={:1s}", 
                                ", INT_INH_VCORE={:1s}", ", INT_INH_VOTHER={:1s}", ", INT_INH_CAN={:1s}" ],
                        [ [8, 9], [10, 11], [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                [
                        7,
                        [ "INT_DURATION={:1s}", ", INT_INH_ALL={:1s}", ", INT_INH_VSNS={:1s}", ", INT_INH_VPRE={:1s}", 
                                ", INT_INH_VCORE={:1s}", ", INT_INH_VOTHER={:1s}", ", INT_INH_CAN={:1s}" ],
                        [ [8, 9], [10, 11], [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ] ],      # 4
#...............................................................................
        [ "-----INIT_INH_INT-----", 
                [
                        5,
                        [ "INT_ING_5={:1s}", ", INT_ING_4={:1s}", ", INT_ING_3={:1s}", ", INT_ING_2={:1s}", 
                                ", INT_ING_1={:1s}" ],
                        [ [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                [
                        5,
                        [ "INT_ING_5={:1s}", ", INT_ING_4={:1s}", ", INT_ING_3={:1s}", ", INT_ING_2={:1s}", 
                                ", INT_ING_1={:1s}" ],
                        [ [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ] ],      # 5
#...............................................................................
        [ "--LONG_DURATION_TIMER-", not_imp_yet, not_imp_yet ],      # 6
#...............................................................................
        [ "------NOT_USED(7)-----", not_imp_yet, not_imp_yet ],      # 7
#...............................................................................
        [ "-------HW_CONFIG------", 
                [
                        6,
                        [ "LS_DETECT={:1s}", ", VCCA_PNP_DET={:1s}", ", VCCA_HW={:1s}", ", VAUX_HW={:1s}", 
                                ", DFS_HW1={:1s}", ", DBG_HW={:1s}" ],
                        [ [8, 9], [10, 11], [11, 12], [12, 13], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 8
#...............................................................................
        [ "-------WU_SOURCE------", 
                [
                        8,
                        [ "IO_5_WU={:1s}", ", IO_4_WU={:1s}", ", IO_3_WU={:1s}", ", IO_2_WU={:1s}", 
                                ", IO_0_WU={:1s}", ", AUTO_WU={:1s}", ", LDT_WU={:1s}", ", PHY_WU={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ],
                ], 
                not_imp_yet ],      # 9
#...............................................................................
        [ "-------DEVICE_ID------", 
                [
                        3,
                        [ "VCORE_1:0={:2s}", ", PHY_1:0={:2s}", ", DEV_REV_2:0={:3s}"],
                        [ [8, 10], [10, 12], [13, 16] ]
                ], 
                not_imp_yet ],      # 10
#...............................................................................
        [ "-------IO_INPUT-------", 
            [
                5,
                [ "IO_5={:1s}", ", IO_4={:1s}", ", IO_3={:1s}", ", IO_2={:1s}", ", IO_0={:1s}" ],
                [ [8, 9], [9, 10], [11, 12], [12, 13], [15, 16] ]
            ], 
             not_imp_yet ],      # 11
#...............................................................................
        [ "-------DIAG_VPRE------", 
                [
                        7,
                        [ "BoB={:1s}", ", VPRE_STATE={:1s}", ", TWARN_PRE={:1s}", ", TSD_PRE={:1s}", 
                                ", VPRE_OV={:1s}", ", VPRE_UV={:1s}", ", ILM_PRE={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12], [12, 13], [13, 14], [14, 15] ]
                ], 
                not_imp_yet ],      # 12
#...............................................................................
        [ "-------DIAG_VCORE-----", 
                [
                        5,
                        [ "VCORE_STATE={:1s}", ", TWARN_CORE={:1s}", ", TSD_CORE={:1s}", 
                                ", VCORE_FB_OV={:1s}", ", VCORE_FB_UV={:1s}"],
                        [ [9, 10], [10, 11], [11, 12], [12, 13], [13, 14]]
                ], 
                not_imp_yet ],      # 13
#...............................................................................
        [ "-------DIAG_VCCA------", 
                [
                        6,
                        [ "TWARN_CCA={:1s}", ", TSD_CCA={:1s}", ", VCCA_OV={:1s}", ", VCCA_UV={:1s}", 
                                ", ILIM_CCA={:1s}", ", ILIM_CCA_OFF={:1s}" ],
                        [ [10, 11], [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 14
#...............................................................................
        [ "-------DIAG_VAUX------", 
                [
                        5, 
                        [ "TSD_AUX={:1s}", ", VAUX_OV={:1s}", ", VAUX_UV={:1s}", ", ILIM_AUX={:1s}", 
                                ", ILIM_AUX_OFF={:1s}" ],
                        [ [11, 12], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 15
#...............................................................................
        [ "----DIAG_VSUP_VCAN----", 
                [
                        7,
                        [ "VSNS_UV={:1s}", ", VSUP_VU_7={:1s}", ", IPFF={:1s}", ", TSD_CAN={:1s}", 
                                ", VCAN_OV={:1s}", ", VCA_UV={:1s}", ", ILIM_CAN={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12], [12, 13], [13, 14], [14, 15] ]
                ], 
                not_imp_yet ],      # 16
#...............................................................................
        [ "------DIAG_CAN_1------", 
                [  
                     7,
                        [ "CANH_BATT={:1s}", ", CANH_GND={:1s}", ", CANL_BATT={:1s}", ", CANL_GND={:1s}", 
                                ", CAN_DOM={:1s}", ", RXD_REC={:1s}", ", TXD_DOM={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12], [12, 13], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 17
#...............................................................................
        [ "------DIAG_CAN_2------", 
                [  
                     2,
                        [ "CAN_OT={:1s}", ", CAN_OC={:1s}" ],
                        [ [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 18
#...............................................................................
        [ "-------DIAG_SPI-------", 
            [ 
                4, 
                [ "SPI_ERR={:1s}", ", SPI_CLK={:1s}", ", SPI_REQ={:1s}", ", SPI_PARITY={:1s}" ],
                [ [8, 9], [10, 11], [12, 13], [14, 15] ] 
            ], 
            not_imp_yet ],      # 19
#...............................................................................
        [ "-----NOT_USED(20)-----", not_imp_yet, not_imp_yet ],      # 20
#...............................................................................
        [ "---------MODE---------", 
            [
                5, 
                [ "VKAM_EN={:1s}", ", INIT={:1s}", ", NORMAL={:1s}", ", DFS={:1s}", ", LPOFF={:1s}" ],
                [ [8, 9], [12, 13], [13, 14], [14, 15], [15, 16] ]
            ], 
            [  
                 4,
                [ "VKAM_EN={:1s}", ", LPOFF_AUTO_WU={:1s}", ", GO_LPOFF={:1s}", ", INT_REQ={:1s}" ],
                [ [8, 9], [9, 10], [10, 11], [11, 12] ]
            ]
        ],      # 21
#...............................................................................

        [ "-------REG_MODE-------", 
            [
                4,
                [ "VCORE_EN={:1s}", ", VCC_EN={:1s}", ", VAUX_EN={:1s}", ", VCAN_EN={:1s}" ],
                [ [12, 13], [13, 14], [14, 15], [15, 16] ]
            ], 
            [
                4,
                [ "VCORE_EN={:1s}", ", VCC_EN={:1s}", ", VAUX_EN={:1s}", ", VCAN_EN={:1s}" ],
                [ [8, 9], [9, 10], [10, 11], [11, 12] ]
            ] ],      # 22
#...............................................................................
        [ "------IO_OUT_MUX------", 
            [
                3,
                [ "IO_OUT_4_EN={:1s}", ", IO_OUT_4={:1s}", ", AMUX_2:0={:3s}" ],
                [ [8, 9], [9, 10], [13, 16] ]
            ], 
            [
                3,
                [ "IO_OUT_4_EN={:1s}", ", IO_OUT_4={:1s}", ", AMUX_2:0={:3s}" ],
                [ [8, 9], [9, 10], [13, 16] ]
            ]
             ],      # 23
#...............................................................................
        [ "-------CAN_MODE-------", 
            [
                3,
                [ "CAN_MODE={:2s}", ", CAN_AUTO_DIS={:1s}", ", CAN_WU={:1s}" ],
                [ [8, 10], [10, 11], [14, 15] ]
            ], 
            [
                3,
                [ "CAN_MODE={:2s}", ", CAN_AUTO_DIS={:1s}", ", CAN_WU={:1s}" ],
                [ [8, 10], [10, 11], [14, 15] ]
            ] ],      # 24
#...............................................................................
        [ "-----NOT_USED(25)-----", not_imp_yet, not_imp_yet ],      # 25
#...............................................................................
        [ "----LDT_AFTER_RUN_1---", 
                [ 
                        1,
                        [ "B15:08={:8s}" ],
                        [ [8, 16] ]
                ], 
                [
                        1,
                        [ "B15:08={:8s}" ],
                        [ [8, 16] ]
                ] ],      # 26
#...............................................................................
        [ "----LDT_AFTER_RUN_2---", 
                [
                        1,
                        [ "B07:00={:8s}" ],
                        [ [8, 16] ]
                ], 
                [
                        1,
                        [ "B07:00={:8s}" ],
                        [ [8, 16] ]
                ] ],      # 27
#...............................................................................
        [ "-----LDT_WAKE_UP_1----", 
                [
                        1,
                        [ "B23:16={:8s}" ],
                        [ [8, 16] ]
                ], 
                [
                        1,
                        [ "B23:16={:8s}" ],
                        [ [8, 16] ]
                ] ],      # 28
#...............................................................................
        [ "-----LDT_WAKE_UP_2----", 
                [
                        1,
                        [ "B15:08={:8s}" ],
                        [ [8, 16] ]
                ], 
                [
                        1,
                        [ "B15:08={:8s}" ],
                        [ [8, 16] ]
                ] ],      # 29
#...............................................................................
        [ "-----LDT_WAKE_UP_3----", 
                [
                        1,
                        [ "B07:00={:8s}" ],
                        [ [8, 16] ]
                ], 
                [
                        1,
                        [ "B07:00={:8s}" ],
                        [ [8, 16] ]
                ] ],      # 30
#...............................................................................
        [ "-----NOT_USED(31)-----", not_imp_yet, not_imp_yet ],      # 31
#...............................................................................
        [ "-----NOT_USED(32)-----", not_imp_yet, not_imp_yet ],      # 32
#...............................................................................
        [ "----INIT_FS1B_TIMING--", 
                [
                        1,
                        [ "FS1B_TIME_3:0={:4s}" ], 
                        [ [12, 16 ] ]
                ], 
                [
                        1,
                        [ "FS1B_TIME_3:0={:4s}" ], 
                        [ [8, 12 ] ]
                ] ],      # 33
#...............................................................................
        [ "---------BIST---------", 
            [
                8,
                [ "SPI_FS_ERR={:1s}", ", SPI_FS_CLK={:1s}", ", SPI_FS_REQ={:1s}", ", SPI_FS_PARITY={:1s}", 
                    ", LBIST_OK={:1s}", ", ABIST2_FS1B_OK={:1s}", ", ABIST2_VAUX_OK={:1s}", ", ABIST_OK={:1s}"],
                [ [8, 9], [9, 10], [10, 11], [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]]
            ], 
            [
                2,
                [ "ABIST2_FS1B={:1s}", ", ABIST2_VAUX={:1s}" ],
                [ [9, 10], [10, 11] ]
            ] ],      # 34
#...............................................................................
        [ "----INIT_SUPERVISOR---", 
                [
                        4,
                        [ "VCORE_5D={:1s}", ", VCCA_5D={:1s}", ", VAUX_5D={:1s}", ", FS1B_TIME_RANGE={:1s}" ],
                        [ [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                [
                        4,
                        [ "VCORE_5D={:1s}", ", VCCA_5D={:1s}", ", VAUX_5D={:1s}", ", FS1B_TIME_RANGE={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12] ]
                ] ],      # 35
#...............................................................................
        [ "------INIT_FAULT------", 
                [
                        3,
                        [ "FLT_ERR_FS={:1s}", ", FS1B_CAN_IMPACT={:1s}", ", FLT_ERR_IMP_1:0={:2s}" ],
                        [ [12, 13], [13, 14], [14, 16] ]
                ], 
                [
                        3,
                        [ "FLT_ERR_FS={:1s}", ", FS1B_CAN_IMPACT={:1s}", ", FLT_ERR_IMP_1:0={:2s}" ],
                        [ [8, 9], [9, 10], [10, 12] ]
                ] ],      # 36
#...............................................................................
        [ "-------INIT_FSSM------", 
                [
                        4,
                        [ "IO_45_FS={:1s}", ", IO_23_FS={:1s}", ", PS={:1s}", ", RSTB_DURATION={:1s}" ],
                        [ [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                [
                        4,
                        [ "IO_45_FS={:1s}", ", IO_23_FS={:1s}", ", PS={:1s}", ", RSTB_DURATION={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12] ]
                ] ],      # 37
#...............................................................................
        [ "----INIT_SF_IMPACT----", 
                [
                        3,
                        [ "TDLY_TDUR={:1s}", ", DIS_8S={:1s}", ", WD_IMPACT_1:0={:2s}" ],
                        [ [12, 13], [13, 14], [14, 16]]
                ],
                [
                        3,
                        [ "TDLY_TDUR={:1s}", ", DIS_8S={:1s}", ", WD_IMPACT_1:0={:2s}" ],
                        [ [8, 9], [9, 10], [10, 12]]
                ] ],      # 38
#...............................................................................
        [ "-------WD_WINDOW------", 
                [
                    1,
                    [ "WD_WINDOW={:4s}"],
                    [ [12, 16] ]
                ], 
                [
                    1,
                    [ "WD_WINDOW={:4s}"],
                    [ [8, 12] ]
                ] ],      # 39
#...............................................................................
        [ "--------WD_LFSR-------", not_imp_yet, not_imp_yet ],      # 40
#...............................................................................
        [ "-------WD_ANSWER------", 
                [
                        8,
                        ["RSTB={:1s}", ", FSxB={:1s}", ", WD_BAD_DATA={:1s}", ", FSO_G={:1s}", 
                                ", IO_FS_G={:1s}", ", WD_BAD_TIMING={:1s}", ", ERR_INT_HW={:1s}", ", ER_INT_SW={:1s}"],
                        [ [8, 9], [9, 10], [10, 11], [11, 12], 
                                [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 41
#...............................................................................
        [ "-----RELEASE_FSxB-----", 
                [
                    3,
                    [ "FS1B_SNS={:1s}", ", FS0B_SNS={:1s}", ", RSTB_SNS={:1s}" ],
                    [ [13, 14], [14, 15], [15, 16] ]
                ], 
                [
                    1,
                    [ "RELEASE_FSxB_7:0={:8s}"],
                    [ [8, 16] ]
                ] ],      # 42
#...............................................................................
        [ "---SF_OUTPUT_REQUEST--", 
                [
                        4,
                        [ "FS1B_REQ={:1s}", ", FS1B_DLY_REQ={:1s}", ", FS0B_REQ={:1s}", ", RSTB_REQ={:1s}" ],
                        [ [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                [
                        4,
                        [ "FS1B_REQ={:1s}", ", FS1B_DLY_REQ={:1s}", ", FS0B_REQ={:1s}", ", RSTB_REQ={:1s}" ],
                        [ [8, 9], [9, 10], [10, 11], [11, 12] ]
                ] ],      # 43
#...............................................................................
        [ "-----INIT_WD_CNT------", 
                [
                        2,
                        [ "WD_CNT_ERR_1:0={:2s}", ", WD_CNT_RFR_1:0={:2s}" ],
                        [ [12, 14], [14, 16] ]
                ], 
                [
                        2,
                        [ "WD_CNT_ERR_1:0={:2s}", ", WD_CNT_RFR_1:0={:2s}" ],
                        [ [8, 10], [10, 12] ]
                ] ],      # 44
#...............................................................................
        [ "-----DIAG_SF_IOs------", 
                [
                        6,
                        [ "RSTB_EXT={:1s}", ", RSTB_DIAG={:1s}", ", FS0B_DIAG_1:0={:2s}", ", FS1B_DIAG_1:0={:2s}", 
                                ", IO_23_FAIL={:1s}", ", IO_45_FAIL={:1s}" ],
                        [ [8, 9], [9, 10], [10, 12], [12, 14], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 45
#...............................................................................
        [ "------WD_COUNTER------", 
                [ 
                    2,
                    [ "WD_ERR={:3s}", ", WD_RFR={:3s}" ],
                    [ [8, 11], [12,15] ]
                ], 
                not_imp_yet ],      # 46
#...............................................................................
        [ "------DIAG_SF_ERR-----", 
                [
                    5,
                    ["FLT_ERR={:3s}", ", V2P5_M_A_OV={:1s}", ", V2P5_M_D_OV={:1s}", ", FCRBM_OV={:1s}", ", FCRBM_UV={:1s}" ],
                    [ [8, 11], [12, 13], [13, 14], [14, 15], [15, 16] ]
                ], 
                not_imp_yet ],      # 47
#...............................................................................
        [ "-----NOT_USED(48)-----", not_imp_yet, not_imp_yet ],      # 48
#...............................................................................
        [ "INIT_VCORE_OVUV_IMPACT", 
                [
                    2,
                    [ "VCORE_FS_OV_1:0={:2s}", ", VCORE_FS_UV_1:0={:2s}" ],
                    [ [12, 14], [14, 16] ]
                ], 
                [
                    2,
                    [ "VCORE_FS_OV_1:0={:2s}", ", VCORE_FS_UV_1:0={:2s}" ],
                    [ [8, 10], [10, 12] ]
                ] ],      # 49
#...............................................................................
        [ "-INIT_VCCA_OVUV_IMPACT", 
                [
                    2,
                    [ "VCCA_FS_OV_1:0={:2s}", ", VCCA_FS_UV_1:0={:2s}" ],
                    [ [12, 14], [14, 16] ]
                ], 
                [
                    2,
                    [ "VCCA_FS_OV_1:0={:2s}", ", VCCA_FS_UV_1:0={:2s}" ],
                    [ [8, 10], [10, 12] ]
                ] ],      # 50
#...............................................................................
        [ "-INIT_VAUX_OVUV_IMPACT", 
                [
                    2,
                    [ "VAUX_FS_OV_1:0={:2s}", ", VAUX_FS_UV_1:0={:2s}" ],
                    [ [12, 14], [14, 16] ]
                ], 
                [
                    2,
                    [ "VAUX_FS_OV_1:0={:2s}", ", VAUX_FS_UV_1:0={:2s}" ],
                    [ [8, 10], [10, 12] ]
                ] ],      # 51
#...............................................................................
        [ "------DEVICE_ID_FS----", 
                [
                    2,
                    [ "DFS_HW2={:1s}", ", FS1={:1s}" ],
                    [ [14, 15], [15, 16] ]
                ], 
                not_imp_yet ]      # 52
    
    ]


################################################################################
#   Functions
################################################################################
NUM_DBG_MSGS = 6
DbgMsgs = \
        [
            "NotDefined(0)",
            "InPeriodic_PeriodsToWaitGt0(1)",
            "InPeriodic_GoodWdService(2)",
            "InPeriodic_ServicingWd(3)",
            "NotYetTimeToServiceWd(4)",
            "EnteringWatchdogRecovery(5)"
        ]


#---------------------------------------------------------------------------------------
#  decodeSbcDbgMsg()
#---------------------------------------------------------------------------------------
def decodeSbcDbgMsg( mosi_bstr ):
    out_str = "SBC_DbgMsg: "
#    context_bit = mosi_bstr[9:10]
    msg_bits = mosi_bstr[9:16]
    msg_int = int( msg_bits, base=2)
#    out_str = "SBC_DbgMsg: context_bit={:1s}, msg_bits={:6s}, msg_int={:d}".format( context_bit, msg_bits, msg_int )
    if msg_int > NUM_DBG_MSGS:
            out_str = out_str + "UNDEFINED"
    else:
            out_str = out_str + DbgMsgs[ msg_int ]
    return out_str

#---------------------------------------------------------------------------------------
#  decodeRead()
#---------------------------------------------------------------------------------------

def decodeRead( register_num, miso_bstr ):
    [ a, parm_list, b ] = RegTab[ register_num ]
    [ num_fields, field_list, index_list ] =  parm_list
    out_str = ""
    if num_fields == 0:
        out_str = "... read decoding - TBD"
    else:
        out_str = "(r): "
        for inx in range(num_fields):
            [ start_inx, end_inx ] = index_list[ inx ]
            out_str = out_str + field_list[inx].format( miso_bstr[ start_inx : end_inx ] )
    return out_str


#---------------------------------------------------------------------------------------
#  decodeWrite()
#---------------------------------------------------------------------------------------
def decodeWrite( register_num, mosi_bstr ):
    [ a, b, parm_list ] = RegTab[ register_num ]
    [ num_fields, field_list, index_list ] =  parm_list
    out_str = ""

    # Special handling for LDT_WAKE_UP_3, used for debugging...
    if register_num == 30:
        out_str = decodeSbcDbgMsg( mosi_bstr )
    else:
        if num_fields == 0:
                out_str = "... write decoding - TBD"
        else:
                out_str = "(w): "
                for inx in range(num_fields):
                        [ start_inx, end_inx ] = index_list[ inx ]
                        out_str = out_str + field_list[inx].format( mosi_bstr[ start_inx : end_inx ] )
    return out_str


#---------------------------------------------------------------------------------------
#  regName()
#---------------------------------------------------------------------------------------
def regName( register_num ):
    [ reg_name, a, b] = RegTab[ register_num ]
    return reg_name


#---------------------------------------------------------------------------------------
#  Fv_PrintBigLine()
#---------------------------------------------------------------------------------------
def Fv_PrintBigLine( Le_OutFile_file ):
    Le_OutFile_file.write( "********************************************************************************\n" )
#end Fv_PrintBigLine

#---------------------------------------------------------------------------------------
#  Fv_PrintTitleBlock()
#---------------------------------------------------------------------------------------
def Fv_PrintTitleBlock( Le_OutFile_file, Pe_FileName_str, Pe_NumRows_int ):
        # Print out title bar at startup.
        Le_Now_str = str( datetime.now() )

        Fv_PrintBigLine( Le_OutFile_file )
        Le_OutFile_file.write( "*****\n" )
        Le_OutFile_file.write( "*****  {:s}  (v{:s})\n".format( SBC_SPI_DECODER_NAME, SBC_SPI_DECODER_VER) )
        Le_OutFile_file.write( "*****\n" )
        Le_OutFile_file.write( "*****  Date/Time: {:s}\n".format( Le_Now_str ) )
        Le_OutFile_file.write( "*****\n" )
        Le_OutFile_file.write( "*****  Input CSV file: {:s}\n".format( Pe_FileName_str ) )
        Le_OutFile_file.write( "*****  Number of rows: {:d}\n".format( Pe_NumRows_int ) )
        Le_OutFile_file.write( "*****\n" )
        Fv_PrintBigLine( Le_OutFile_file )
        Le_OutFile_file.write( "\n" )
# end Fv_PrintTitleBlock()


#=======================================================================================
#   Main processing logic
#=======================================================================================



# Print the command line arguments...
if len(sys.argv) > 1:
    print("Command line arguments")
    for i, arg in enumerate( sys.argv[1:]):
        print(f"   Argument {i+1}: {arg}")
        if i == 0 :
            Ge_CsvInFileName_str = arg
        elif i == 1 :
            Ge_OutputFile_str = arg
else:
     print("Error: No command line arguments provided. ")

print( "Ge_CsvInFileName_str = {:s}".format(Ge_CsvInFileName_str))
print( "Ge_OutputFile_str = {:s}".format(Ge_OutputFile_str))




# Expected columns:
#  [  0     1     2          3         4     5    ]
#  [ name  type  start_time  duration  mosi  miso ]

Se_CsvInFile_handle = pd.read_csv(
        Ge_CsvInFileName_str, 
        header=0,                     # Row number containing column labels and marking the start of the data.
        skip_blank_lines=True, 
        index_col=None, 
        comment="#"
        )

Le_OutFile_file = open( Ge_OutputFile_str, "w" )

Se_NumRows_int = Se_CsvInFile_handle.shape[0]
Se_NumCols_int = Se_CsvInFile_handle.shape[1]

        # Fix a peculiarity of pandas, it misrepresents the number of rows.
#        if Se_BlkCfgDataNumRows_Cnt > 2:
#            Se_BlkCfgDataNumRows_Cnt = Se_BlkCfgDataNumRows_Cnt - 1

print("**** Input Application Block Configuration...")
print( "  Data from ", Ge_CsvInFileName_str )
print( "  Number of rows:", Se_NumRows_int )
print( "  Number of columns:", Se_NumCols_int )
blk_column_names = Se_CsvInFile_handle.columns.values.tolist()
#blk_row_labels = Se_CsvInFile_handle.index.values.tolist()
print( blk_column_names)
#print( blk_row_labels )
Se_CsvInFile_handle.info()

Fv_PrintTitleBlock( Le_OutFile_file, Ge_CsvInFileName_str, Se_NumRows_int )



Le_LastTime_float = float(0)
Le_FirstRow_b = True
Le_dt_float = float(0)

# Print title.
Se_Title_str = \
    "----------------------------------------------------------------------------------------------------------------------------------\n" +\
    "-Row-  --Time--  MOSI  MISO  --dt--  --binary(MOSI)--  --binary(MISO)--  R/W  M/FS  reg  ------RegName---------  ---FieldValues---\n" +\
    "----------------------------------------------------------------------------------------------------------------------------------\n"

# Print the Title
Le_OutFile_file.write( Se_Title_str )

# Process the "result" rows in the spreadsheet.
for Le_Row_int in range( 0, Se_NumRows_int ):
#    print( " row ", Le_Row_int )
    Le_RowType_str = Se_CsvInFile_handle.iat[ Le_Row_int, 1 ]
#    print( " Le_RowType_str is ", Le_RowType_str)
    if Le_RowType_str == "result" :
        Le_StartTime_str = Se_CsvInFile_handle.iat[ Le_Row_int, 2 ]
        Le_StartTime_float = float( Le_StartTime_str )
        if Le_FirstRow_b:
            dt_f = 0.0
            Le_FirstRow_b = False
        else:
            dt_f = ( Le_StartTime_float - Le_LastTime_float ) * 1000000
            
        Le_LastTime_float = Le_StartTime_float


        Le_RawMosi_str = Se_CsvInFile_handle.iat[ Le_Row_int, 4 ]
        Le_Mosi_str = Le_RawMosi_str[2:]
        Le_Mosi_int = int( Le_Mosi_str, 16)
        Le_MosiBin_str = format( Le_Mosi_int, '016b')

        Le_RawMiso_str = Se_CsvInFile_handle.iat[ Le_Row_int, 5 ]
        Le_Miso_str = Le_RawMiso_str[2:]
        Le_Miso_int = int( Le_Miso_str, 16)
        Le_MisoBin_str = format( Le_Miso_int, '016b')

        read_write_ind = Le_MosiBin_str[0:1]
        if read_write_ind == '0':
            read_write_ind = 'R'
        else:
            read_write_ind = 'W'

        main_fs_ind = Le_MosiBin_str[1:2]
        if main_fs_ind == '0':
            main_fs_ind = 'M'
        else:
            main_fs_ind = 'FS'

        register_str = Le_MosiBin_str[1:7]
        
        register_num = int( register_str, 2)

        dt_i = int( dt_f )
        output_line = \
                "{:5d}".format( Le_Row_int ) \
                + "  {0:8.6f}".format( Le_StartTime_float ) \
                + "  {0:4s}".format( Le_Mosi_str ) \
                + "  {0:4s}".format( Le_Miso_str) \
                + "  {0:6d}".format( dt_i ) \
                + "  {0:16s}".format( Le_MosiBin_str ) \
                + "  {0:16s}".format( Le_MisoBin_str ) \
                + "   {0:2s}".format( read_write_ind ) \
                + "   {0:3s}".format( main_fs_ind ) \
                + "  {0:2d}".format( register_num ) \
                + "   {:19s}".format( regName( register_num ) )

        if read_write_ind == 'R':
            output_line = output_line + "  " + decodeRead( register_num, Le_MisoBin_str )
        else:
            output_line = output_line + "  " + decodeWrite( register_num, Le_MosiBin_str )

        Le_OutFile_file.write( output_line + "\n" )

"""""
        # example of decodeRead() for DIAG_SPI.
        miso_bstr = "0010011010101010"
        decoded_str = "SPI_ERR={:1s}, SPI_CLL={:1s}, SPI_REQ={:1s}, SPI_PARITY={:1s}".format( miso_bstr[8:9], miso_bstr[10:11], miso_bstr[12:13], miso_bstr[14:15])
        test_parm_list = [ 
                4, 
                [ "SPI_ERR={:1s}", ", SPI_CLL={:1s}", ", SPI_REQ={:1s}", ", SPI_PARITY={:1s}" ],
                [ [8, 9], [10, 11], [12, 13], [14, 15] ] 
                 ]
        decoded_str = decodeRead( 19, miso_bstr )
        #print( decoded_str )
"""
    # end if

# end for

# Output record content:
# row  time_stamp  mosi_hex  miso_hex  dt  binary_miso  binary_mosi  R/W  M/FS  RegName  Fields

#    print( "\n" )
#    print( "Row: ", row_inx, " data: " )
#    for col_inx in range( 1, ws.max_column + 1 ):
#        cell = ws.cell(row=row_inx, column=col_inx )
#        print( cell.value, end=" " )




