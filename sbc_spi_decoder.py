# sbc_spi_decoder.py
#   This file decodes SPI messages from the NXP SBC, captured from the Saleae analyzer.

# Command line arguments:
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
from openpyxl import load_workbook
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
#-------------------------------------------------------------------------------
SBC_SPI_DECODER_NAME    = "SBC SPI Decoder"
SBC_SPI_DECODER_VER     = "1.0.0"
REG_NAME_LEN = 22

################################################################################
#   Global Data
################################################################################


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
                        5,
                        [ "B15:08={:8s}", " => spt_reset_test_status={:2s}", ", spt_io_test_status_e={:2s}", 
                                ", spt_fccu_test_status_e={:2s}", ", spt_status_e={:2s}" ],
                        [ [8, 16], [8, 10], [10, 12], [12, 14], [14, 16] ]
                ], 
                [
                        5,
                        [ "B15:08={:8s}", " => spt_reset_test_status={:2s}", ", spt_io_test_status_e={:2s}", 
                                ", spt_fccu_test_status_e={:2s}", ", spt_status_e={:2s}" ],
                        [ [8, 16], [8, 10], [10, 12], [12, 14], [14, 16] ]
                ] ],      # 26
#...............................................................................
        [ "----LDT_AFTER_RUN_2---", 
                [
                        6,
                        [ "B07:00={:8s}", " => stored_data_avail_b={:1s}", ", vld_app_b={:1s}", ", bat_fail={:1s}",
                                ", bl_app_reprog_rqst_b={:1s}", ", bl_ecu_reset_rqst_b={:1s}" ],
                        [ [8, 16], [8, 9], [9, 10], [10, 11], [11, 12], [12, 13] ]
                ], 
                [
                        6,
                        [ "B07:00={:8s}", " => stored_data_avail_b={:1s}", ", vld_app_b={:1s}", ", bat_fail={:1s}",
                                ", bl_app_reprog_rqst_b={:1s}", ", bl_ecu_reset_rqst_b={:1s}" ],
                        [ [8, 16], [8, 9], [9, 10], [10, 11], [11, 12], [12, 13] ]
                ] ],      # 27
#...............................................................................
        [ "-----LDT_WAKE_UP_1----", 
                [
                        9,
                        [ "B23:16={:8s}",
                                " => at_por_io_5_b={:1s}",      ", at_por_io_4_b={:1s}", 
                                ", at_por_io_3_b={:1s}",        ", at_por_io_2_b={:1s}", 
                                ", at_por_io_0_b={:1s}",        ", at_por_auto_b={:1s}", 
                                ", at_por_ldt_b={:1s}",         ", at_por_phy_b={:1s}" ],
                        [ [8, 16],
                                [8, 9], [9, 10], 
                                [10, 11], [11, 12], 
                                [12, 13], [13, 14], 
                                [14, 15], [15, 16] ]
                ], 
                [
                        9,
                        [ "B23:16={:8s}",
                                " => at_por_io_5_b={:1s}",      ", at_por_io_4_b={:1s}", 
                                ", at_por_io_3_b={:1s}",        ", at_por_io_2_b={:1s}", 
                                ", at_por_io_0_b={:1s}",        ", at_por_auto_b={:1s}", 
                                ", at_por_ldt_b={:1s}",         ", at_por_phy_b={:1s}" ],
                        [ [8, 16],
                                [8, 9], [9, 10], 
                                [10, 11], [11, 12], 
                                [12, 13], [13, 14], 
                                [14, 15], [15, 16] ]
                ] ],      # 28
#...............................................................................
        [ "-----LDT_WAKE_UP_2----", 
                [
                        9,
                        [ "B15:08={:8s}", 
                                " => spi_err_actv_b={:1s}", ", lbist_err_actv_b={:1s}", 
                                ", abist1_err_actv_b={:1s}", ", abist2_fs1b_err_actv_b={:1s}", 
                                ", abist2_vaux_err_actv_b={:1s}", ", fs1b_short_actv_b={:1s}", 
                                ", init_1to4_err_actv_b={:1s}", ", init_5to11_err_actv_b={:1s}" ],
                        [ [8, 16], 
                                [8, 9], [9, 10], 
                                [10, 11], [11, 12], 
                                [12, 13], [13, 14], 
                                [14, 15], [15, 16] ]
                ], 
                [
                        9,
                        [ "B15:08={:8s}", 
                                " => spi_err_actv_b={:1s}", ", lbist_err_actv_b={:1s}", 
                                ", abist1_err_actv_b={:1s}", ", abist2_fs1b_err_actv_b={:1s}", 
                                ", abist2_vaux_err_actv_b={:1s}", ", fs1b_short_actv_b={:1s}", 
                                ", init_1to4_err_actv_b={:1s}", ", init_5to11_err_actv_b={:1s}" ],
                        [ [8, 16], 
                                [8, 9], [9, 10], 
                                [10, 11], [11, 12], 
                                [12, 13], [13, 14], 
                                [14, 15], [15, 16] ]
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
NUM_APP_DBG_MSGS = 10
AppDbgMsgs = \
        [
                "Null App msg",         # 0
                "IN_APP",               # 1
                "IN_INIT_MODE",         # 2
                "IN_STEP",              # 3
                "SERVICING_SBC_WD",     # 4
                "SYNCHING_WITH_SBC_WD", # 5
                "IN_RSM_SOFT_RESET__A", # 6
                "IN_RSM_SOFT_RESET__B", # 7
                "IN_RSM_SOFT_RESET__C", # 8
                "IN_RSM_SOFT_RESET__D"  # 9
        ]

NUM_BL_DBG_MSGS = 6
BlDbgMsgs = \
        [
                "Null BL msg",          # 0
                "IN_BL",                # 1
                "DELAY_ACTV",           # 2
                "DELAY_NOT_ACTV",       # 3
                "BRANCHING_TO_APP",     # 4
                "PERF_BL_INIT"          # 5
        ]


#---------------------------------------------------------------------------------------
#  decodeSbcDbgMsg()
#---------------------------------------------------------------------------------------
def decodeSbcDbgMsg( mosi_bstr ):
    out_str = "SBC_DbgMsg: "
    context_bit = mosi_bstr[9:10]
    msg_bits = mosi_bstr[10:16]
    msg_int = int( msg_bits, base=2)
#    out_str = "SBC_DbgMsg: context_bit={:1s}, msg_bits={:6s}, msg_int={:d}".format( context_bit, msg_bits, msg_int )

    if context_bit == '1':
        # Context is App
        out_str = out_str + "(App) "
        if msg_int > NUM_APP_DBG_MSGS:
                out_str = out_str + "UNDEFINED"
        else:
                out_str = out_str + AppDbgMsgs[ msg_int ]
    else:
        # Context is BL
        out_str = out_str + " (BL) "
        if msg_int > NUM_BL_DBG_MSGS:
                out_str = out_str + "UNDEFINED"
        else:
                out_str = out_str + BlDbgMsgs[ msg_int ]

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
        # If the most significant bit is 1, it's a debug message.
        ms_bit = mosi_bstr[8:9]
#        out_str = "SBC_DbgMsg: ms_bit={:1s}".format( ms_bit )

        if ms_bit == '1':
                out_str = decodeSbcDbgMsg( mosi_bstr )


#        else:
#                if num_fields == 0:
#                        out_str = "... write decoding - TBD"
#                else:
#                        out_str = "(w): "
#                        for inx in range(num_fields):
#                                [ start_inx, end_inx ] = index_list[ inx ]
#                                out_str = out_str + field_list[inx].format( mosi_bstr[ start_inx : end_inx ] )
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
#  printBigLine()
#---------------------------------------------------------------------------------------
def printBigLine():
    print( "********************************************************************************" )

#---------------------------------------------------------------------------------------
#  printBigLine()
#---------------------------------------------------------------------------------------
def printTitleBlock( file_name, num_rows ):
        # Print out title bar at startup.
        now = datetime.now()

        printBigLine()
        print( "*****" )
        print( "*****  {:s}  (v{:s})".format( SBC_SPI_DECODER_NAME, SBC_SPI_DECODER_VER) )
        print( "*****" )
        print( "*****  Date/Time:", now )
        print( "*****" )
        print( "*****  Input CSV file:", file_name )
        print( "*****  Number of rows:", num_rows )
        print( "*****" )
        printBigLine()
        print( "" )



#=======================================================================================
#   Main processing logic
#=======================================================================================

csv_file_name = str( sys.argv[1] )


# print( "Number of arguments:", len(sys.argv), "arguments." )
# print( "Argument List:", str(sys.argv) )

#inx = 0
#for name in sys.argv:
#    print( "Arg[", inx, "] = ", str( sys.argv[inx]) )
#    inx = inx + 1


# Expected columns:
#  [  1     2     3          4         5     6    ]
#  [ name  type  start_time  duration  mosi  miso ]
wb = load_workbook(csv_file_name)
ws = wb.active
#print( "Number of rows:", ws.max_row+1 )
#print( "Number of columns:", ws.max_column+1 )
#print( "Using: \n",
#        " column 2 (", (ws.cell( row=1, column=2 )).value, ")", "\n",
#        " column 3 (", (ws.cell( row=1, column=3 )).value , ")", "\n",
#        " column 5 (", (ws.cell( row=1, column=5 )).value , ")", "\n", 
#        " column 6 (", (ws.cell( row=1, column=6 )).value , ")"
#        )

printTitleBlock( csv_file_name, ws.max_row+1 )


last_time_f = float(0)
first_row_b = True
dt_f = float(0)

# Print title.
title = \
    "----------------------------------------------------------------------------------------------------------------------------------\n" +\
    "-Row-  --Time--  MOSI  MISO  --dt--  --binary(MOSI)--  --binary(MISO)--  R/W  M/FS  reg  ------RegName---------  ---FieldValues---\n" +\
    "----------------------------------------------------------------------------------------------------------------------------------"

# Print the Title
print( title )

# Process the "result" rows in the spreadsheet.
for row_inx in range( 2, ws.max_row + 1 ):
    row_type = (ws.cell( row=row_inx, column=2 )).value
    if row_type == "result" :
        start_time = (ws.cell( row=row_inx, column=3 )).value
        start_time_f = float( start_time )
        if first_row_b:
            dt_f = 0.0
            first_row_b = False
        else:
            dt_f = ( start_time_f - last_time_f ) * 1000000
            
        last_time_f = start_time_f


        raw_mosi = (ws.cell( row=row_inx, column=5 )).value
        mosi_str = raw_mosi[2:]
        mosi_int = int( mosi_str, 16)
        mosi_bstr = format( mosi_int, '016b')

        raw_miso = (ws.cell( row=row_inx, column=6 )).value
        miso_str = raw_miso[2:]
        miso_int = int( miso_str, 16)
        miso_bstr = format( miso_int, '016b')

        read_write_ind = mosi_bstr[0:1]
        if read_write_ind == '0':
            read_write_ind = 'R'
        else:
            read_write_ind = 'W'

        main_fs_ind = mosi_bstr[1:2]
        if main_fs_ind == '0':
            main_fs_ind = 'M'
        else:
            main_fs_ind = 'FS'

        register_str = mosi_bstr[1:7]
        
        register_num = int( register_str, 2)

        dt_i = int( dt_f )
        output_line = \
                "{:5d}".format( row_inx ) \
                + "  {0:8.6f}".format( start_time ) \
                + "  {0:4s}".format( mosi_str ) \
                + "  {0:4s}".format( miso_str) \
                + "  {0:6d}".format( dt_i ) \
                + "  {0:16s}".format( mosi_bstr ) \
                + "  {0:16s}".format( miso_bstr ) \
                + "   {0:2s}".format( read_write_ind ) \
                + "   {0:3s}".format( main_fs_ind ) \
                + "  {0:2d}".format( register_num ) \
                + "   {:19s}".format( regName( register_num ) )

        if read_write_ind == 'R':
            output_line = output_line + "  " + decodeRead( register_num, miso_bstr )
        else:
            output_line = output_line + "  " + decodeWrite( register_num, mosi_bstr )

        print( output_line )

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




