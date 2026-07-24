# -*- coding: utf-8 -*-
# Copyright 2026 The Android Open Source Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
import subprocess

# === Target configuration ===
TARGET_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP_PATH = os.path.join(TARGET_DIR, "Android.bp")

# === Source configuration ===
SRC_ROOTS = [
    "src",
]
EXTRA_SRCS = [
    "scripts/gn/stub.cpp",
]
INCLUDE_EXTENSIONS = [".cpp"]

# === Template ===
DEFAULT_APPLICABLE_LICENSES = ['external_vulkan-utility-libraries_license']

VISIBILITY = [':__subpackages__']

LICENSE_KINDS = ['SPDX-license-identifier-Apache-2.0']

LICENSE_TEXT = ['LICENSE']

HEADER_LIBS = ['vulkan_headers_vvl']

EXPORT_HEADER_LIB_HEADERS = ['vulkan_headers_vvl']

EXPORT_INCLUDE_DIRS = ['include']

LOCAL_INCLUDE_DIRS = [
    "include",
    "src",
]

CFLAGS = [
    "-DVK_ENABLE_BETA_EXTENSIONS",
    "-DVK_USE_PLATFORM_ANDROID_KHR",
    "-Wno-error",
    "-Wno-unused-parameter",
    "-Wno-missing-field-initializers",
]

APEX_AVAILABLE = [
    "//apex_available:platform",
    "com.android.graphics",
]

TEMPLATE = """// Copyright (C) 2026 The Android Open Source Project
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

// WARNING: This is auto-generated file. Do not modify, since changes will
// be lost! Modify scripts/gen_android_bp.py instead.

package {
    default_applicable_licenses: [{DEFAULT_APPLICABLE_LICENSES}],
}

license {
    name: "external_vulkan-utility-libraries_license",
    visibility: [{VISIBILITY}],
    license_kinds: [
{LICENSE_KINDS}    ],
    license_text: [
{LICENSE_TEXT}    ],
}

cc_library_static {
    name: "libvulkan_utility_libraries",
    srcs: [
{SRC_FILES}    ],
    header_libs: [
{HEADER_LIBS}    ],
    export_header_lib_headers: [
{EXPORT_HEADER_LIB_HEADERS}    ],
    export_include_dirs: [
{EXPORT_INCLUDE_DIRS}    ],
    local_include_dirs: [
{LOCAL_INCLUDE_DIRS}    ],
    cflags: [
{CFLAGS}    ],
    sdk_version: "current",
    stl: "libc++_static",
    apex_available: [
{APEX_AVAILABLE}    ],
    min_sdk_version: "36",
}
"""


# === Helper functions ===
def getSourceFiles():
    sources = []

    # Add extra explicit sources
    for extraSrc in EXTRA_SRCS:
        absPath = os.path.join(TARGET_DIR, extraSrc)
        if os.path.exists(absPath):
            sources.append(extraSrc)

    # Walk source roots
    for srcRoot in SRC_ROOTS:
        baseDir = os.path.join(TARGET_DIR, srcRoot)
        if not os.path.exists(baseDir):
            continue
        for root, dirs, files in os.walk(baseDir):
            for f in sorted(files):
                ext = os.path.splitext(f)[1]
                if ext in INCLUDE_EXTENSIONS:
                    absPath = os.path.join(root, f)
                    relPath = os.path.relpath(absPath, TARGET_DIR)
                    sources.append(relPath)

    sources.sort()
    return sources


def genBpStringList(items, is_single_line=False):
    if not items:
        return ""
    if is_single_line:
        return ", ".join(f'"{item}"' for item in items)
    return "".join(f'        "{item}",\n' for item in items)


# === Main ===
if __name__ == "__main__":
    if not os.path.exists(TARGET_DIR):
        raise SystemExit(f"Error: Repo root {TARGET_DIR} does not exist.")

    sourceFiles = getSourceFiles()

    bpContent = TEMPLATE.replace("{SRC_FILES}", genBpStringList(sourceFiles))
    bpContent = bpContent.replace("{APEX_AVAILABLE}", genBpStringList(APEX_AVAILABLE))
    bpContent = bpContent.replace("{CFLAGS}", genBpStringList(CFLAGS))
    bpContent = bpContent.replace("{LOCAL_INCLUDE_DIRS}", genBpStringList(LOCAL_INCLUDE_DIRS))
    bpContent = bpContent.replace("{EXPORT_INCLUDE_DIRS}", genBpStringList(EXPORT_INCLUDE_DIRS))
    bpContent = bpContent.replace("{EXPORT_HEADER_LIB_HEADERS}", genBpStringList(EXPORT_HEADER_LIB_HEADERS))
    bpContent = bpContent.replace("{HEADER_LIBS}", genBpStringList(HEADER_LIBS))
    bpContent = bpContent.replace("{LICENSE_TEXT}", genBpStringList(LICENSE_TEXT))
    bpContent = bpContent.replace("{LICENSE_KINDS}", genBpStringList(LICENSE_KINDS))
    bpContent = bpContent.replace("{VISIBILITY}", genBpStringList(VISIBILITY, is_single_line=True))
    bpContent = bpContent.replace("{DEFAULT_APPLICABLE_LICENSES}", genBpStringList(DEFAULT_APPLICABLE_LICENSES, is_single_line=True))

    with open(BP_PATH, "w") as f:
        f.write(bpContent)

    try:
        subprocess.run(["bpfmt", "-w", BP_PATH], check=True)
        print(f"Generated and formatted {BP_PATH}")
    except FileNotFoundError:
        print(f"Generated {BP_PATH} (bpfmt not found for formatting)")
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"Failed to format {BP_PATH}: {e}")
