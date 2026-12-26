# Copyright (c) 2026 Gabor Seljan. All rights reserved.
# Licensed under the MIT License.

from datetime import datetime
from pathlib import Path

ENCODING          = 'simple'
VALIDATION        = True
REGULARIZATION    = False

FEATURE_RANGE_MAX_SIMPLE = 0.646464646464
FEATURE_RANGE_MAX_PRODUCT = (pow(64, 6)) / pow(10, 11) # 0.68719476736
FEATURE_RANGE_MAX = FEATURE_RANGE_MAX_SIMPLE if ENCODING == 'simple' else FEATURE_RANGE_MAX_PRODUCT

DATASET_BALANCED  = False
DATASET           = 'balanced' if DATASET_BALANCED else 'imbalanced'

PROJECT_ROOT      = Path(__file__).resolve().parents[1]
DATA_DIR          = PROJECT_ROOT / 'data'
TRAINING_DIR      = DATA_DIR / 'training' / DATASET
VALID_ARCHIVE     = TRAINING_DIR / 'valid.zip'
CRASH_ARCHIVE     = TRAINING_DIR / 'crash.zip'
ORIGINAL_ARCHIVE  = DATA_DIR / 'fuzzing' / 'original.zip'

OUTPUT_DIR        = PROJECT_ROOT / 'outputs'
FIGURE_DIR        = OUTPUT_DIR / 'figures' / 'learning' / DATASET
LOG_DIR           = OUTPUT_DIR / 'logs' / 'fit' / datetime.now().strftime('%Y%m%d-%H%M%S')
MODEL_DIR         = OUTPUT_DIR / 'models' / 'notebook' / DATASET
MODEL_PATH        = MODEL_DIR / 'model.onnx'
SCALER_PATH       = MODEL_DIR / 'scaler.bin'

NUM_FEATURES      = 256
TEST_SIZE         = 0.25                      # Default is 0.25
BATCH_SIZE        = 32                        # Default is 32
LEARNING_RATE     = 0.001                     # Default is 0.001
SEED              = None                      # Default is None
N_SPLITS          = 4                         # Default is 4
EPOCHS            = 10                        # Default is 10
VERBOSE           = 0                         # Default is 0

# Increase for lower FP and higher precision yielding less files.
# Decrease for lower FN and higher recall yielding more files.
THRESHOLD         = 0.50                      # Default is 0.50

LABEL_NEGATIVE    = 0
LABEL_POSITIVE    = 1

CHARMAP           = {
    "A":64, "N":13, "a":26, "n":39, "0":52,
    "B":1,  "O":14, "b":27, "o":40, "1":53,
    "C":2,  "P":15, "c":28, "p":41, "2":54,
    "D":3,  "Q":16, "d":29, "q":42, "3":55,
    "E":4,  "R":17, "e":30, "r":43, "4":56,
    "F":5,  "S":18, "f":31, "s":44, "5":57,
    "G":6,  "T":19, "g":32, "t":45, "6":58,
    "H":7,  "U":20, "h":33, "u":46, "7":59,
    "I":8,  "V":21, "i":34, "v":47, "8":60,
    "J":9,  "W":22, "j":35, "w":48, "9":61,
    "K":10, "X":23, "k":36, "x":49, "+":62,
    "L":11, "Y":24, "l":37, "y":50, "/":63,
    "M":12, "Z":25, "m":38, "z":51, "=":0,
}
