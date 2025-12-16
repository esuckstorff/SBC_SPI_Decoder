# sbc_log_filter.py
#   This reads a SBC SPI Decoded text file, and outputs the lines that match the desired filter values. 

# Input:
#   1   <sbc_log_decoded_file>       (should be a text file)
#   2   <sbc_log_filtered_file>      (should be a text file)
# 

# Output:
#  The following is printed for each "result" row (event):
#   original row number
#   start_time
#   raw mosi value, in hex
#   raw miso value, in hex
#   read or write indicator
#   main or fail-safe indicator
#   register number
#   register name
#   decoded miso/mosi, depending on operation and register
#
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
#-------------------------------------------------------------------------------
Ce_SbcLogFilterName_str    = "SBC Log Filter"
Ce_SbcLogFilterVer_str     = "0.1.0"

Ce_MaxNumInputLinesCnt_int     = 1000000

# Ce_StartingLinesToSkipCnt_int - Indicates the number of starting lines to skip before starting to filter.
Ce_StartingLinesToSkipCnt_int = 15

# Ce_StartFilteringTime_float - Start filtering after this time stamp.
Ce_StartFilteringTime_float       = 1.5


#---------------------------------------------------------------------------------------
#  class SbcTimeStamp 
#       Class to record the SBC register values used to represent the timestamp,
#       and compute the timestamp value based on the register values seen.
#       The timestamp is built from the values of the following SBC LDT registers, 
#       when received in the following order:
#       LDT_WAKE_UP_2, LDT_WAKE_UP_1, LDT_AFTER_RUN_2, LDT_AFTER_RUN_1.
#       All must be received in the correct order for the timestamp to be valid and
#       computed.
#       Receiving the LDT_WAKE_UP_2 will implicitly reset the value.
#---------------------------------------------------------------------------------------
class SbcTimeStamp:
    def __init__( self ):
        self.Fe_HaveWakeUp2_b = False
        self.Fe_HaveWakeUp1_b = False
        self.Fe_HaveAfterRun2_b = False
        self.Fe_HaveAfterRun1_b = False
        self.Fe_WakeUp2_str = "0"
        self.Fe_WakeUp1_str = "0"
        self.Fe_AfterRun2_str = "0"
        self.Fe_AfterRun1_str = "0"
        self.Fe_Val_int = 0
        self.Fe_Vld_b = False
    # end __init__

    def SetWakeUp2( self, Pe_WakeUp2_str ):
        if self.Fe_HaveWakeUp2_b == False :
            # Reset the set of received registers.
            self.Fe_HaveWakeUp2_b = True
            self.Fe_HaveWakeUp1_b = False
            self.Fe_HaveAfterRun2_b = False
            self.Fe_HaveAfterRun1_b = False
            self.Fe_Vld_b = False
            self.Fe_WakeUp2_str = Pe_WakeUp2_str
#            print ("Storing Fe_WakeUp2_str: {:s}\n".format( self.Fe_WakeUp2_str ) )
    # end SetWakeUp2()

    def SetWakeUp1( self, Pe_WakeUp1_str ):
        if (
            (self.Fe_HaveWakeUp2_b == True) 
            and (self.Fe_HaveWakeUp1_b == False) 
            ) :
            self.Fe_HaveWakeUp1_b = True
            self.Fe_WakeUp1_str = Pe_WakeUp1_str
#            print ("Storing Fe_WakeUp1_str: {:s}\n".format( self.Fe_WakeUp1_str ) )
        else:
            # Wrong order, reset everything
#            print ("Entering SetWakeUp1(), wrong order" )
            self.Clr()
    # end SetWakeUp1()

    def SetAfterRun2( self, Pe_AfterRun2_str ):
        if (
            (self.Fe_HaveWakeUp2_b == True) 
            and (self.Fe_HaveWakeUp1_b == True) 
            and (self.Fe_HaveAfterRun2_b == False) 
            ) :
            self.Fe_HaveAfterRun2_b = True
            self.Fe_AfterRun2_str = Pe_AfterRun2_str
#            print ("Storing Fe_AfterRun2_str: {:s}\n".format( self.Fe_AfterRun2_str ) )
        else:
            # Wrong order, reset everything
#            print ("Entering SetAfterRun2(), wrong order" )
            self.Clr()
    # end SetAfterRun2()

    def SetAfterRun1( self, Pe_AfterRun1_str ):
        if (
            (self.Fe_HaveWakeUp2_b == True) 
            and (self.Fe_HaveWakeUp1_b == True) 
            and (self.Fe_HaveAfterRun2_b == True) 
            and (self.Fe_HaveAfterRun1_b == False) 
            ) :
            self.Fe_HaveAfterRun1_b = True
            self.Fe_AfterRun1_str = Pe_AfterRun1_str
#            print ("Storing Fe_AfterRun1_str: {:s}\n".format( self.Fe_AfterRun1_str ) )
        else:
            # Wrong order, reset everything
#            print ("Entering SetAfterRun1(), wrong order" )
            self.Clr()
    # end SetAfterRun1()

    def PrintState( self ):
        print(
            "   Fe_HaveWakeUp2_b: {:d}\n"
            "   Fe_HaveWakeUp1_b: {:d}\n"
            "   Fe_HaveAfterRun2_b: {:d}\n"
            "   Fe_HaveAfterRun1_b: {:d}\n"
            "   Fe_WakeUp2_str: {:s}\n"
            "   Fe_WakeUp1_str: {:s}\n"
            "   Fe_AfterRun2_str: {:s}\n"
            "   Fe_AfterRun1_str: {:s}\n"
            "   Fe_Val_int: {:d}\n"
            "   Fe_Vld_b: {:d}\n"
            .format(
                self.Fe_HaveWakeUp2_b,
                self.Fe_HaveWakeUp1_b,
                self.Fe_HaveAfterRun2_b,
                self.Fe_HaveAfterRun1_b,
                self.Fe_WakeUp2_str,
                self.Fe_WakeUp1_str,
                self.Fe_AfterRun2_str,
                self.Fe_AfterRun1_str,
                self.Fe_Val_int,
                self.Fe_Vld_b
                )
            )

    def Get( self ):
        if (
            (self.Fe_HaveWakeUp2_b == True) 
            and (self.Fe_HaveWakeUp1_b == True) 
            and (self.Fe_HaveAfterRun1_b == True) 
            and (self.Fe_HaveAfterRun2_b == True)
            ) :
#            print( "Entering Get()" )
            Le_WakeUp2_int = int( self.Fe_WakeUp2_str, base=2)
#            print( "Le_WakeUp2_int: {:d}".format( Le_WakeUp2_int ) )
            Le_WakeUp1_int = int( self.Fe_WakeUp1_str, base=2)
#            print( "Le_WakeUp1_int: {:d}".format( Le_WakeUp1_int ) )
            Le_AfterRun2_int = int( self.Fe_AfterRun2_str, base=2)
#            print( "Le_AfterRun2_int: {:d}".format( Le_AfterRun2_int ) )
            Le_AfterRun1_int = int( self.Fe_AfterRun1_str, base=2)
#            print( "Le_AfterRun1_int: {:d}".format( Le_AfterRun1_int ) )
#            print( 
#                  "Le_WakeUp2_int: {:d}, "
#                  "Le_WakeUp1_int: {:d}, "
#                  "Le_AfterRun2_int: {:d}, "
#                  "Le_AfterRun1_int: {:d}\n".format(
#                    Le_WakeUp2_int, Le_WakeUp1_int, Le_AfterRun2_int, Le_AfterRun1_int
#                    ) 
#                  )
            self.Fe_Val_int = (
                (Le_WakeUp2_int << 24 ) 
                + ( Le_WakeUp1_int << 16 ) 
                + ( Le_AfterRun2_int << 8 ) 
                + Le_AfterRun1_int )
            self.Fe_Vld_b = True
            return self.Fe_Val_int
        else:
            return 0
    # end Get()

    def Clr( self ):
        self.Fe_HaveWakeUp2_b = False
        self.Fe_HaveWakeUp1_b = False
        self.Fe_HaveAfterRun2_b = False
        self.Fe_HaveAfterRun1_b = False
        self.Fe_WakeUp2_str = "0"
        self.Fe_WakeUp1_str = "0"
        self.Fe_AfterRun2_str = "0"
        self.Fe_AfterRun1_str = "0"
        self.Fe_Vld_b = False
        self.Fe_Val_int = 0
    # end Clr()

#end class SbcTimeStamp




################################################################################
#   Global Data
################################################################################

Ge_OutputFile_str = "sbc_spi_log_decoded.txt"

Ga_RegNumsToKeep_list = [ 
                            "21",   # MODE
                            "34",   # BIST
                            "26",   # LDT_AFTER_RUN_1
                            "27",   # LDT_AFTER_RUN_2
                            "28",   # LDT_WAKE_UP_1
                            "29",   # LDT_WAKE_UP_2
                            "30",   # LDT_WAKE_UP_3
                            "46",   # WD_COUNTER
                            "41",   # WD_ANSWER
                        ]



################################################################################
#   Functions
################################################################################


#---------------------------------------------------------------------------------------
#  Fv_PrintBigLine()
#---------------------------------------------------------------------------------------
def Fv_PrintBigLine( Le_OutFile_file ):
    Le_OutFile_file.write( "********************************************************************************\n" )
#end Fv_PrintBigLine


#---------------------------------------------------------------------------------------
#  Fv_PrintTimeStamp()
#---------------------------------------------------------------------------------------
def Fv_PrintTimeStamp( 
            Pe_OutFile_file, 
            Pe_RowNum_str, 
            Pe_Time_str, 
            Pe_SbcTS_obj
                      ):
#    print( " Pe_WakeUp2_int binary: b{:08b}".format( Pe_WakeUp2_int))
#    print( " Pe_Wakeup1_int binary: b{:08b}".format( Pe_Wakeup1_int))
#    print( " Pe_AfterRun2_int binary: b{:08b}".format( Pe_AfterRun2_int))
#    print( " Pe_AfterRun1_int binary: b{:08b}".format( Pe_AfterRun1_int))
    Le_TimeStamp_int = Pe_SbcTS_obj.Get()
#    print( " Le_TimeStamp_int binary: b{:032b}".format( Le_TimeStamp_int))


    Pe_OutFile_file.write( " ==> Timestamp in LDT regs: {:d}\n".format( Le_TimeStamp_int) )
# end Fv_PrintTimeStamp()


#---------------------------------------------------------------------------------------
#  Fv_PrintTitleBlock()
#---------------------------------------------------------------------------------------
def Fv_PrintTitleBlock( Pe_OutFile_file, Pe_FileName_str ):
        # Print out title bar at startup.
        Le_Now_str = str( datetime.now() )

        Fv_PrintBigLine( Pe_OutFile_file )
        Pe_OutFile_file.write( "*****\n" )
        Pe_OutFile_file.write( "*****  {:s}  (v{:s})\n".format( Ce_SbcLogFilterName_str, Ce_SbcLogFilterVer_str) )
        Pe_OutFile_file.write( "*****\n" )
        Pe_OutFile_file.write( "*****  Date/Time: {:s}\n".format( Le_Now_str ) )
        Pe_OutFile_file.write( "*****\n" )
        Pe_OutFile_file.write( "*****  Input Decoded File: {:s}\n".format( Pe_FileName_str ) )
        Pe_OutFile_file.write( "*****\n" )
        Fv_PrintBigLine( Pe_OutFile_file )
        Pe_OutFile_file.write( "\n" )
# end Fv_PrintTitleBlock()

#---------------------------------------------------------------------------------------
#  Fv_PrintBigLine()
#---------------------------------------------------------------------------------------
def Fv_PrintBigLine( Pe_OutFile_file ):
    Pe_OutFile_file.write( "********************************************************************************\n" )
#end Fv_PrintBigLine


#---------------------------------------------------------------------------------------
#  Fv_PrintHdr()
#---------------------------------------------------------------------------------------
def Fv_PrintHdr( Pe_OutFile_file):
    Pe_OutFile_file.write(
        "-------------------------------------------------------------------------------------------------------------------------------------\n"
        )

#    print( "-Row--  ---Time---  MOSI  MISO  --dt--  --binary(MOSI)--  --binary(MISO)--  R/W  M/FS  reg  ------RegName---------  ---FieldValues---" )
    Pe_OutFile_file.write( 
        "{:>6s}  {:>10s}  {:4s}  {:4s}  {:>6s}  {:16s}  {:16s}  {:3s}  {:4s}  {:3s}  {:22s}  {:s}\n".format( 
            "-Row--", 
            "---Time---",
            "MOSI",
            "MISO",  
            "--dt--",  
            "--binary(MOSI)--",  
            "--binary(MISO)--",  
            "R/W",  
            "M/FS",  
            "reg",  
            "------RegName---------", 
            "---FieldValues---" 
            )
        )
    Pe_OutFile_file.write(
        "-------------------------------------------------------------------------------------------------------------------------------------\n"
        )

# end Fv_PrintHdr()




#=======================================================================================
#   Main processing logic
#=======================================================================================

# Expected words:
#  [ 0    1     2     3     4   5         6         7    8     9    10       11          ]
#  [ row  time  MOSI  MISO  dt  bin_MOSI  bin_MISO  R/W  M/FS  reg  RegName  FieldValues ]

"""
# Test the SbcTimeStamp class
Ge_TestTs = SbcTimeStamp()

LdtWakeUp2_str      = "0000000010101010" # 0x00AA
LdtWakeUp1_str      = "0000000011111111" # 0x00FF
LdtAfterRun2_str    = "0000000001010101" # 0x0055
LdtAfterRun1_str    = "0000000010001000" # 0x0088

# Just load 4 correct values.
print( "Loading 4 correct value..." )
Ge_TestTs.SetWakeUp2( LdtWakeUp2_str )
#Ge_TestTs.PrintState()
Ge_TestTs.SetWakeUp1(LdtWakeUp1_str)
#Ge_TestTs.PrintState()
Ge_TestTs.SetAfterRun2(LdtAfterRun2_str)
#Ge_TestTs.PrintState()
Ge_TestTs.SetAfterRun1(LdtAfterRun1_str)
#Ge_TestTs.PrintState()

print( "Ge_TestTs.Get() = {:d}". format( Ge_TestTs.Get() ) )

# Load values out of order...
print( "Load values out of order..." )

#   Load only WakeUp1
#   Load only AfterRun2
#   Load only AfterRun1
print( "Load WakeUp1, AfterRun2, AfterRun1 ..." )
Ge_TestTs.SetWakeUp1(LdtWakeUp1_str)
Ge_TestTs.PrintState()
Ge_TestTs.SetAfterRun2(LdtAfterRun2_str)
Ge_TestTs.PrintState()
Ge_TestTs.SetAfterRun1(LdtAfterRun1_str)
Ge_TestTs.PrintState()
print( "Ge_TestTs.Get() = {:d}". format( Ge_TestTs.Get() ) )

#   Load Wakeup2, Wakeup1
print( "Load Wakeup2, Wakeup1 ..." )
Ge_TestTs.SetWakeUp2( LdtWakeUp2_str )
Ge_TestTs.PrintState()
Ge_TestTs.SetWakeUp1(LdtWakeUp1_str)
Ge_TestTs.PrintState()
print( "Ge_TestTs.Get() = {:d}". format( Ge_TestTs.Get() ) )

#   Load After2, Wakeup2
print( "Load After2, Wakeup1 ..." )
Ge_TestTs.SetAfterRun2(LdtAfterRun2_str)
Ge_TestTs.PrintState()
Ge_TestTs.SetWakeUp2( LdtWakeUp2_str )
Ge_TestTs.PrintState()
print( "Ge_TestTs.Get() = {:d}". format( Ge_TestTs.Get() ) )
"""

Ge_SbcTS = SbcTimeStamp()


# Print the command line arguments...
if len(sys.argv) > 1:
    print("Command line arguments")
    for i, arg in enumerate( sys.argv[1:]):
        print(f"   Argument {i+1}: {arg}")
        if i == 0 :
            Ge_SbcLogDecodedFileName_str = arg
        elif i == 1 :
            Ge_SbcLogFilteredFileName_str = arg
else:
     print("Error: No command line arguments provided. ")


print( "Ge_SbcLogDecodedFileName_str = {:s}".format(Ge_SbcLogDecodedFileName_str))
print( "Ge_SbcLogFilteredFileName_str = {:s}".format(Ge_SbcLogFilteredFileName_str))

Le_OutFile_file = open( Ge_SbcLogFilteredFileName_str, "w" )

Fv_PrintTitleBlock( Le_OutFile_file, Ge_SbcLogDecodedFileName_str )

Le_WakeUp2_str = "0"
Le_WakeUp1_str = "0"
Le_AfterRun2_str = "0"
Le_AfterRun1_str = "0"

try:
    # Open the input file and process the lines ...
    with open(Ge_SbcLogDecodedFileName_str, "r") as Le_Infile:
        # Read all lines into a list of lines
        La_Lines_list = Le_Infile.readlines()

        Le_LineCnt_int = 0
        Le_SkipLineCnt_int = 0
        # Strip leading and trailing whitespace.

        Fv_PrintHdr(Le_OutFile_file)

        for Le_Line_str in La_Lines_list:

            # ... Increment the line count.
            Le_LineCnt_int = Le_LineCnt_int + 1

            # ... Skip past the "starting lines to skip lines"
            if Le_LineCnt_int < Ce_StartingLinesToSkipCnt_int:
                Le_SkipLineCnt_int = Le_SkipLineCnt_int + 1
                continue

            # ... Process the line...
#                Le_StrippedLine_str = Le_Line_str.strip()
            Le_StrippedLine_str = Le_Line_str
#                print( "{:s}".format(Le_StrippedLine_str))
            Le_Words_list = Le_StrippedLine_str.split(maxsplit=11)

#                Le_OutFile_file.write( "{:s}\n".format(Le_StrippedLine_str) )

            if len( Le_Words_list ) > 11:
                # Assign the words in the line to local variables.
                [ 
                    Le_Row_str,
                    Le_Time_str,
                    Le_MOSI_str,
                    Le_MISO_str,
                    Le_dt_str,
                    Le_BinMOSI_str,
                    Le_BinMISO_str,
                    Le_R_W_str,
                    Le_M_FS_str,
                    Le_Reg_str,
                    Le_RegName_str, 
                    Le_FieldValues_str
                    
                ] = [  
                    Le_Words_list[0],
                    Le_Words_list[1],
                    Le_Words_list[2],
                    Le_Words_list[3],
                    Le_Words_list[4],
                    Le_Words_list[5],
                    Le_Words_list[6],
                    Le_Words_list[7],
                    Le_Words_list[8],
                    Le_Words_list[9],
                    Le_Words_list[10],
                    Le_Words_list[11]
                ]
            else:
                Le_Time_str = "0"

            if float( Le_Time_str) > Ce_StartFilteringTime_float :

                Le_LineCnt_int = Le_LineCnt_int + 1
                if Le_LineCnt_int < Ce_MaxNumInputLinesCnt_int:

                    # Perform the filtering...

                    if Le_Reg_str in Ga_RegNumsToKeep_list:

                        # Echo the line to the output file.
                        Le_OutFile_file.write(
                            "{:>6s}  {:>10s}  {:4s}  {:4s}  {:>6s}  {:16s}  {:16s}  {:3s}  {:4s}  {:3s}  {:22s}  {:s}".format( 

                                Le_Row_str, 
                                Le_Time_str,
                                Le_MOSI_str,
                                Le_MISO_str,
                                Le_dt_str,
                                Le_BinMOSI_str,
                                Le_BinMISO_str,
                                Le_R_W_str,
                                Le_M_FS_str,
                                Le_Reg_str,
                                Le_RegName_str, 
                                Le_FieldValues_str
                                )
                            )
                        
                        # Do special processing on this line.

                        if Le_Reg_str == "29":      # LDT_WAKE_UP_2
                            Le_WakeUp2_str = Le_BinMISO_str[8:16]
                            Ge_SbcTS.SetWakeUp2( Le_WakeUp2_str )
                        elif Le_Reg_str == "28":    # LDT_WAKE_UP_1
                            Le_WakeUp1_str = Le_BinMISO_str[8:16]
                            Ge_SbcTS.SetWakeUp1( Le_WakeUp1_str )
                        elif Le_Reg_str == "27":    # LDT_AFTER_RUN_2
                            Le_AfterRun2_str = Le_BinMISO_str[8:16]
                            Ge_SbcTS.SetAfterRun2( Le_AfterRun2_str )
                        elif Le_Reg_str == "26":    # LDT_AFTER_RUN_1
                            Le_AfterRun1_str = Le_BinMISO_str[8:16]
                            Ge_SbcTS.SetAfterRun1( Le_AfterRun1_str )

                            Fv_PrintTimeStamp( 
                                        Le_OutFile_file, 
                                        Le_Row_str, 
                                        Le_Time_str, 
                                        Ge_SbcTS
                                        )

                    # end if Le_Reg_str in Ga_RegNumsToKeep_list:
                # end if Le_LineCnt_int < Ce_MaxNumInputLinesCnt_int:
            # end if float( Le_Time_str) > Ce_StartFilteringTime_float :
        # end for Le_Line_str in La_Lines_list:
    # end with open()
#end try




except FileNotFoundError:
    print("Error: The file {:s} was not found.".format(Ge_SbcLogDecodedFileName_str))
except Exception as e:
     print(f"An error occurred: {e}")



