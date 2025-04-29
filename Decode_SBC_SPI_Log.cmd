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
::	-) Output files from Saleae are in a CSV format (comma separated values).  
::		The desired spi log should first be opened in MS Excel and saved as an .xlsx file with the
::		name sbc_spi_log.xlsm.  This is the assumed input file.
::	-) The output will be routed to sbc_spi_log_decoded.txt, in the current working directory.

:: Set the script file path. 
::SET SBC_SPI_DECODER="C:\ONE\Projects\BootLoaders\05_Construction\SBC_SPI_Decoder\sbc_spi_decoder.py"
SET SBC_SPI_DECODER="C:\ONE\Projects\Aries2\06_Test\DebugCanProblem\sbc_spi_decoder.py"

:: Set the input file name
::SET SBC_SPI_LOG_FILE="C:\ONE\Projects\BootLoaders\05_Construction\SBC_SPI_Decoder\test_data\sbc_spi_log.xlsx"
SET SBC_SPI_LOG_FILE="C:\ONE\Projects\Aries2\06_Test\DebugCanProblem\sbc_spi_log.xlsx"

:: Set the output file name.
SET SBC_SPI_LOG_DECODED_FILE="C:\ONE\Projects\Aries2\06_Test\DebugCanProblem\sbc_spi_log_decoded.txt"


:: Execute the script.
python %SBC_SPI_DECODER%  %SBC_SPI_LOG_FILE%  > %SBC_SPI_LOG_DECODED_FILE%

