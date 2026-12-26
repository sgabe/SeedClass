# -*- coding: utf-8 -*-
#!/usr/bin/env python

"""
CrashDistribute is a Python script to process a CrashSort.log file and distribute crash samples based on bug occurrences.

Example:
    python CrashDistribute.py -l log_file -i ./input_folder -o ./output_folder -s size
"""

__author__    = 'Gabor Seljan'
__version__   = '0.5.3'
__date__      = '2026/02/08'
__copyright__ = 'Copyright (c) 2026 Gabor Seljan'
__license__   = 'MIT'

import os
import re
import sys
import shutil
import random
import logging
import argparse

from collections import defaultdict
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parents[1] / 'outputs' / 'logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S',
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / 'CrashDistribute.log', mode='a'),
        logging.StreamHandler()
    ]
)

print('''
          _____               _     _____  _     _        _ _           _
         / ____|    v{}   | |   |  __ \(_)   | |      (_) |         | |
        | |     _ __ __ _ ___| |__ | |  | |_ ___| |_ _ __ _| |__  _   _| |_ ___
        | |    | '__/ _` / __| '_ \| |  | | / __| __| '__| | '_ \| | | | __/ _ \\
        | |____| | | (_| \__ \ | | | |__| | \__ \ |_| |  | | |_) | |_| | ||  __/
         \_____|_|  \__,_|___/_| |_|_____/|_|___/\__|_|  |_|_.__/ \__,_|\__\___|
'''.format(__version__))


def process_log(path, input_dir=None, output_dir=None, distribution_size=100):
    samples = defaultdict(list)  # Maps function to list of files
    bugs = {}                    # Maps function to (Bug ID, Library name)
    optimized_counts = defaultdict(int)

    pattern = re.compile(
        r'File (\S+) with (\d+) bytes triggered bug (\S+) in (\S+) within (\S+)\.'
    )

    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as file:
            for line in file:
                match = pattern.search(line)
                if match:
                    sample, _, id, function, library = match.groups()
                    samples[function].append(sample)
                    bugs.setdefault(function, (id, library))
    except FileNotFoundError:
        logging.error(f'Log file {path} not found!')
        return

    if input_dir and output_dir:
        if not os.path.isdir(input_dir):
            logging.error(f'Input folder {input_dir} does not exist or is not a directory!')
            sys.exit(1)

        os.makedirs(output_dir, exist_ok=True)

        for function, files in samples.items():
            total_count = len(files)

            if total_count > 10000:
                target_count = min(300, distribution_size, total_count)
            elif total_count > 1000:
                target_count = min(200, distribution_size, total_count)
            elif total_count > 100:
                target_count = min(distribution_size, total_count)
            else:
                target_count = total_count

            # Prefer smaller files
            files_sorted = sorted(
                files,
                key=lambda f: os.path.getsize(os.path.join(input_dir, f))
                if os.path.exists(os.path.join(input_dir, f)) else float('inf')
            )

            candidate_pool = files_sorted[:max(target_count * 2, target_count)]
            selected_files = (
                random.sample(candidate_pool, target_count)
                if len(candidate_pool) > target_count
                else candidate_pool
            )

            copied_files = 0
            for file in selected_files:
                src_path = os.path.join(input_dir, file)
                dest_path = os.path.join(output_dir, file)
                if os.path.exists(src_path):
                    shutil.copy(src_path, dest_path)
                    optimized_counts[function] += 1
                    copied_files += 1
                    if copied_files >= target_count:
                        break

        logging.info('Statistics for optimized collection:')
        for function, count in sorted(optimized_counts.items(), key=lambda x: x[1], reverse=True):
            id, library = bugs[function]
            logging.info(f"{count:6} Bug ID: {id:12} Function: {function:40} Library: {library:20}")
    else:
        logging.info('Summary of bugs identified in the crash samples:')
        sorted_summary = sorted(
            [(len(files), function) for function, files in samples.items()],
            reverse=True
        )
        for count, function in sorted_summary:
            id, library = bugs[function]
            logging.info(f'Count: {count:<6} ID: {id:<12} Function: {function:<40} Library: {library:<20}')

        logging.debug('List of crash samples for each bug:')
        for function, files in samples.items():
            id, library = bugs[function]
            logging.debug(f'Bug ID: {id:<12} Function: {function:<40} Library: {library:<20}')
            for file in files:
                logging.debug(f"\t{file}")


def main():
    parser = argparse.ArgumentParser(
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description='Process a log file and optimize bug distribution across files.',
        prog='CrashDistribute'
    )

    parser.add_argument('-l', '--log', required=True,
                        help='path to the SeedSort log file')
    parser.add_argument('-i', '--input',
                        help='input folder where the crash samples are located')
    parser.add_argument('-o', '--output',
                        help='output folder to save crash samples for optimized bug distribution')
    parser.add_argument('-s', '--size', type=int, default=100,
                        help='target size for bug distribution')
    parser.add_argument('--verbose', action='store_true',
                        help='enable verbose logging')

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    process_log(args.log, args.input, args.output, args.size)


if __name__ == '__main__':
    main()
