@echo off
rem Bien dich ban CUDA (can CUDA Toolkit 12.x va Visual Studio Build Tools 2022, ban C++ x64).
rem Chay tu thu muc goc du an:  scripts\build_cuda.bat        (them "test" de chay kiem thu)
setlocal
set "PATH=%PATH%;%ProgramFiles(x86)%\Microsoft Visual Studio\Installer"
set "VSDEV=%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VSDEV%" set "VSDEV=%ProgramFiles%\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
call "%VSDEV%" >nul || (echo Khong tim thay vcvars64.bat & exit /b 1)
if not defined CUDA_PATH set "CUDA_PATH=%ProgramFiles%\NVIDIA GPU Computing Toolkit\CUDA\v12.8"
if defined CUDA_PATH set "PATH=%CUDA_PATH%\bin;%PATH%"
where nvcc >nul 2>nul || (echo Khong tim thay nvcc: cai CUDA Toolkit & exit /b 1)

rem sm_89 = RTX 40xx. -fmad=false: khong gop nhan-cong (FMA), de lam tron giong ban CPU.
set "NVFLAGS=-O2 -std=c++17 -arch=sm_89 -fmad=false -Xcompiler /fp:precise -Isrc -w"
if not exist build mkdir build
nvcc %NVFLAGS% src\main_integrate_cuda.cu src\cuda\cuda_kernels.cu src\seq\integrate_seq.cpp -o build\integrate_cuda.exe || exit /b 1
nvcc %NVFLAGS% src\main_dot_cuda.cu src\cuda\cuda_kernels.cu src\seq\integrate_seq.cpp -o build\dot_cuda.exe || exit /b 1
nvcc %NVFLAGS% tests\test_cuda.cu src\cuda\cuda_kernels.cu src\seq\integrate_seq.cpp -o build\test_cuda.exe || exit /b 1
echo Da bien dich build\integrate_cuda.exe, build\dot_cuda.exe, build\test_cuda.exe
if /i "%1"=="test" build\test_cuda.exe
