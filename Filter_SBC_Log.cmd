:: Copyright (c) Copyright 2025, ONE
:: 
:: SBC SPI Log Filter
:: 
::	This script will run the sbc_log_filter.py program, using <arg1> as the input.
::
::
:: Requirements/Assumptions:
::	-) Python 3.9.  This should be in the PATH.
::	-) The script should be executed in the directory containing the input file.
::	-) The output will be routed to sbc_spi_log_filtered.txt, in the current working directory.

:: Set the script file path. 
SET SBC_LOG_FILTER_PGM="C:\ONE\GitKraken\SBC_SPI_Decoder\sbc_log_filter.py"

:: Set the input file name
SET SBC_SPI_LOG_DECODED_FILE="C:\ONE\Projects\Aries2\06_Test\Anduril_SBC_WD_Reset\sbc_spi_log__NoDebugJumper__ResetEvery49Secs_20251209_1.txt"

:: Set the output file name.
SET SBC_SPI_LOG_FILTERED_FILE="C:\ONE\Projects\Aries2\06_Test\Anduril_SBC_WD_Reset\sbc_spi_log_filtered__ResetEvery49Secs_20251209_1.txt"

:: Set the python path.
 SET PYTHON="C:\Users\EdSuckstorff\AppData\Local\Microsoft\WindowsApps\python3.exe"


:: Execute the script.
:: %PYTHON%  %SBC_SPI_DECODER%  %SBC_SPI_LOG_FILE%  > %SBC_SPI_LOG_DECODED_FILE%
::python  %SBC_SPI_DECODER%  %SBC_SPI_LOG_FILE%  > %SBC_SPI_LOG_DECODED_FILE%
python  %SBC_LOG_FILTER_PGM%  %SBC_SPI_LOG_DECODED_FILE%  %SBC_SPI_LOG_FILTERED_FILE%

