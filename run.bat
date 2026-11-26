@echo off
cd /d "%~dp0"

py -3 "%~dp0laporan_produksi_harian.py"
if errorlevel 1 (
    python "%~dp0laporan_produksi_harian.py"
)
