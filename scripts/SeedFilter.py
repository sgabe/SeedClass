# -*- coding: utf-8 -*-
#!/usr/bin/env python

"""
SeedFilter is a Python script to group valid samples by file size and filter them based on their variability in a multi-threaded manner.

Example:
    python SeedFilter.py -i ./input_folder -o ./output_folder -v 30 -t 4 --bucket 8
"""

__author__    = 'Gabor Seljan'
__version__   = '0.2.7'
__date__      = '2026/11/08'
__copyright__ = 'Copyright (c) 2026 Gabor Seljan'
__license__   = 'MIT'

import os
import sys
import math
import random
import logging
import argparse

from collections import defaultdict, namedtuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parents[1] / 'outputs' / 'logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S',
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / 'SeedFilter.log', mode='a'),
        logging.StreamHandler()
    ]
)

MAX_PER_GROUP   = 20  # cap selected files per size group
PREFILTER_BYTES = 64  # cheap prefilter

GroupResult = namedtuple('GroupResult', 'selected copied unreadable copy_failed')


def calculate_variance(data1, data2):
    if len(data1) != len(data2):
        return 100.0
    if not data1:
        return 0.0
    differences = sum(abs(b1 - b2) for b1, b2 in zip(data1, data2))
    max_diff = len(data1) * 255
    return (differences / max_diff) * 100.0


def quick_difference(data1, data2, n=PREFILTER_BYTES):
    return sum(abs(a - b) for a, b in zip(data1[:n], data2[:n]))


def group_files_by_size(input_dir, bucket_size):
    size_groups = defaultdict(list)
    total = 0
    for root, _, files in os.walk(input_dir):
        for file in files:
            path = os.path.join(root, file)
            try:
                size = os.path.getsize(path)
                bucket = size // bucket_size
                size_groups[bucket].append(path)
                total += 1
            except OSError:
                logging.warning(f'Could not access file {path}.')
    logging.info(f'Found {total} files in total.')
    return size_groups, total


def filter_files_with_variance(group, threshold, rng=random, data_cache=None):
    filtered = []

    if data_cache is None:
        data_cache = {}
    for file in group:
        try:
            with open(file, 'rb') as f:
                data_cache[file] = f.read()
        except OSError:
            logging.warning(f'Could not read file {file}.')

    files = sorted(data_cache)
    rng.shuffle(files)

    for file1 in files:
        data1 = data_cache[file1]
        unique = True

        for file2 in filtered:
            data2 = data_cache[file2]

            if len(data1) == len(data2) and data1:
                diff = quick_difference(data1, data2)
                if (diff / (len(data1) * 255)) * 100.0 >= threshold:
                    continue

            variance = calculate_variance(data1, data2)
            if variance < threshold:
                unique = False
                break

        if unique:
            filtered.append(file1)

        if len(filtered) >= MAX_PER_GROUP:
            break

    return filtered


def write_selected(file, data, output_dir):
    path = os.path.join(output_dir, os.path.basename(file))
    f = open(path, 'xb')
    try:
        with f:
            f.write(data)
    except BaseException:
        os.remove(path)
        raise


def process_size_group(bucket, group, variance, output_dir, seed=None):
    logging.info(f'Processing size bucket {bucket} ({len(group)} files)')
    rng = random if seed is None else random.Random(f'{seed}:{bucket}')
    data_cache = {}
    selected = filter_files_with_variance(group, variance, rng, data_cache)

    copied = 0
    for file in selected:
        try:
            write_selected(file, data_cache[file], output_dir)
            copied += 1
        except OSError as e:
            logging.error(f'Failed to copy file {file} to {output_dir}: {e}')
    return GroupResult(len(selected), copied, len(group) - len(data_cache), len(selected) - copied)


def main():
    parser = argparse.ArgumentParser(
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description='Group and filter samples based on file size and variance using multithreading.',
        prog='SeedFilter'
    )

    parser.add_argument('-i', '--input', required=True,
                        help='input folder containing all samples')
    parser.add_argument('-o', '--output', required=True,
                        help='new or empty output folder to store the selected samples')
    parser.add_argument('-v', '--variance', type=float, default=30,
                        help='distance threshold in percent, 0 to 100 (defaults to 30)')
    parser.add_argument('-t', '--threads', type=int, default=4,
                        help='number of threads to use (defaults to 4)')
    parser.add_argument('-b', '--bucket', type=int, default=30,
                        help='file size bucket width in bytes (defaults to 30)')
    parser.add_argument('--seed', type=int, default=None,
                        help='integer seed for a reproducible selection order (defaults to random)')

    args = parser.parse_args()

    if args.bucket <= 0:
        logging.error('Bucket size must be a positive integer.')
        sys.exit(1)

    if not math.isfinite(args.variance) or not 0 <= args.variance <= 100:
        logging.error('Variance threshold must be a finite number between 0 and 100.')
        sys.exit(1)

    if args.threads <= 0:
        logging.error('Number of threads must be a positive integer.')
        sys.exit(1)

    if not os.path.isdir(args.input):
        logging.error(f'Input folder {args.input} does not exist or is not a directory!')
        sys.exit(1)

    try:
        if os.path.exists(args.output) and not os.path.isdir(args.output):
            logging.error(f'Output path {args.output} exists and is not a directory!')
            sys.exit(1)
        if os.path.isdir(args.output) and os.listdir(args.output):
            logging.error(f'Output folder {args.output} is not empty!')
            sys.exit(1)
        os.makedirs(args.output, exist_ok=True)
    except OSError as e:
        logging.error(f'Could not prepare output folder {args.output}: {e}')
        sys.exit(1)

    logging.info('Grouping files by approximate size...')
    size_groups, total_files = group_files_by_size(args.input, args.bucket)

    logging.info(f'{len(size_groups)} size buckets identified.')

    selected = copied = unreadable = copy_failed = failed_buckets = 0
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = {}
        for bucket, files in size_groups.items():
            future = executor.submit(process_size_group, bucket, files, args.variance, args.output, args.seed)
            futures[future] = bucket

        for future in as_completed(futures):
            try:
                result = future.result()
            except Exception:
                logging.exception(f'Processing size bucket {futures[future]} failed.')
                failed_buckets += 1
                continue
            selected += result.selected
            copied += result.copied
            unreadable += result.unreadable
            copy_failed += result.copy_failed

    logging.info(f'{len(futures) - failed_buckets} of {len(futures)} size buckets completed: '
                 f'{selected} files selected, {copied} copied to {args.output}.')
    if failed_buckets:
        logging.error(f'{failed_buckets} size buckets failed; their results are unknown and not counted above.')
    if unreadable or copy_failed:
        logging.error(f'{unreadable} files could not be read, {copy_failed} selected files could not be copied.')
    if failed_buckets or unreadable or copy_failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
