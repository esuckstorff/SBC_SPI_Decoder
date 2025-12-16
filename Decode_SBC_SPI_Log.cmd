:: Copyright (c) Copyright 2023, ONE
:: 
:: SBC SPI Log Decoder 
:: 
::	This script will run the sbc_spi_decoder.py program, using <arg1> as the input
::	and outputting the decoded SPI messages to stdout.
::	It is intended to process the Saleae output (in an excel .xlsm file format).
::
::
:: Requirements/Assumptions:
::	-) Python 3.9.  This should be in the PATH.
::	-) The script should be executed in the directory containing the input file.
::	-) Exported files from Saleae are in a CSV format (comma separated values). 
::  -) Set SBC_SPI_LOG_FILE to the full pathname of CSV file exported from Saleae. 
:   -) Set SBC_SPI_LOG_DECODED_FILE to the full pathname of the desired output decoded text file.

:: Set the script file path. 
SET SBC_SPI_DECODER="C:\ONE\GitKraken\SBC_SPI_Decoder\sbc_spi_decoder.py"

:: Set the input file name
::SET SBC_SPI_LOG_FILE="C:\ONE\Projects\Aries2\06_Test\Anduril_Triton_Osc_Problem\sbc_spi_log__TestCase1_withGracefulShutdownThenStartup.csv"
::SET SBC_SPI_LOG_FILE="C:\ONE\Projects\Aries2\Anduril\Triton_Reset_Debugging\sbc_spi_log.csv"
SET SBC_SPI_LOG_FILE="C:\ONE\Projects\Aries2\06_Test\Anduril_SBC_WD_Reset\sbc_spi_log__NoDebugJumper__InitVregAndWdServiceFix_20251216.csv"

:: Set the output file name.
SET SBC_SPI_LOG_DECODED_FILE="C:\ONE\Projects\Aries2\06_Test\Anduril_SBC_WD_Reset\sbc_spi_log__NoDebugJumper__InitVregAndWdServiceFix_20251216.txt"

:: Set the python path.
 SET PYTHON="C:\Users\EdSuckstorff\AppData\Local\Microsoft\WindowsApps\python3.exe"


:: Execute the script.
:: %PYTHON%  %SBC_SPI_DECODER%  %SBC_SPI_LOG_FILE%  > %SBC_SPI_LOG_DECODED_FILE%
::python  %SBC_SPI_DECODER%  %SBC_SPI_LOG_FILE%  > %SBC_SPI_LOG_DECODED_FILE%
python  %SBC_SPI_DECODER%  %SBC_SPI_LOG_FILE%  %SBC_SPI_LOG_DECODED_FILE%

