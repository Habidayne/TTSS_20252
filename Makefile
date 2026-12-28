# Build: mingw32-make (Windows, MinGW-w64 GCC) hoac make (Linux/WSL).
# Cac lenh:  make | make test | make smoke | make clean
CXX       = g++
OPT      ?= -O2
# -ffp-contract=off: tranh khac biet lam tron do FMA giua cac phien ban (de test khop chinh xac)
CXXFLAGS ?= $(OPT) -std=c++17 -fopenmp -ffp-contract=off -Wall -Wextra

ifeq ($(OS),Windows_NT)
EXE := .exe
else
EXE :=
endif

SMOKE_TAG ?= smoke
BUILD := build
SRCS_LIB := src/seq/integrate_seq.cpp src/omp/integrate_omp.cpp src/dot/dot_kernels.cpp
HDRS := $(wildcard src/*/*.hpp)

all: $(BUILD)/integrate$(EXE) $(BUILD)/dot$(EXE) $(BUILD)/test_all$(EXE)

$(BUILD):
	mkdir $(BUILD)

$(BUILD)/integrate$(EXE): src/main_integrate.cpp $(SRCS_LIB) $(HDRS) | $(BUILD)
	$(CXX) $(CXXFLAGS) src/main_integrate.cpp $(SRCS_LIB) -o $@

$(BUILD)/dot$(EXE): src/main_dot.cpp src/dot/dot_kernels.cpp $(HDRS) | $(BUILD)
	$(CXX) $(CXXFLAGS) src/main_dot.cpp src/dot/dot_kernels.cpp -o $@

$(BUILD)/test_all$(EXE): tests/test_all.cpp $(SRCS_LIB) $(HDRS) | $(BUILD)
	$(CXX) $(CXXFLAGS) tests/test_all.cpp $(SRCS_LIB) -o $@

test: all
	$(BUILD)/test_all$(EXE)

smoke: all
	python scripts/run_experiments.py --preset smoke --tag $(SMOKE_TAG)
	python scripts/analyze.py --tag $(SMOKE_TAG)

clean:
	rm -rf $(BUILD)

.PHONY: all test smoke clean
