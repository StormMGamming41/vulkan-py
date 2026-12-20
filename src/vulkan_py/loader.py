
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


import platform
from ctypes import *
from .handles import VkInstance
from .types import VkExtensionProperties, VkLayerProperties
from .enums import VkResult
from .commands import (
    PFN_vkGetInstanceProcAddr, PFN_vkCreateInstance,
    PFN_vkGetDeviceProcAddr, PFN_vkEnumerateInstanceExtensionProperties,
    PFN_vkEnumerateInstanceLayerProperties, PFN_vkEnumerateInstanceVersion
)

def _load_vulkan_library():
    system = platform.system()
    try:
        if system == "Windows":
            return WinDLL("vulkan-1.dll")
        elif system == "Linux":
            return CDLL("libvulkan.so.1")
        elif system == "Darwin":
            return CDLL("libvulkan.dylib")
        raise RuntimeError(f"Unsupported platform: {system}")
    except OSError as e:
        raise RuntimeError(
            "Could not load the Vulkan runtime library. "
            "Make sure Vulkan-capable GPU drivers are installed."
        ) from e

_lib = _load_vulkan_library()

vkGetInstanceProcAddr = _lib.vkGetInstanceProcAddr
vkGetInstanceProcAddr.restype = PFN_vkGetInstanceProcAddr._restype_
vkGetInstanceProcAddr.argtypes = PFN_vkGetInstanceProcAddr._argtypes_

vkGetDeviceProcAddr = _lib.vkGetDeviceProcAddr
vkGetDeviceProcAddr.restype = PFN_vkGetDeviceProcAddr._restype_
vkGetDeviceProcAddr.argtypes = PFN_vkGetDeviceProcAddr._argtypes_

vkCreateInstance_c = _lib.vkCreateInstance
vkCreateInstance_c.restype = PFN_vkCreateInstance._restype_
vkCreateInstance_c.argtypes = PFN_vkCreateInstance._argtypes_

vkEnumerateInstanceExtensionProperties_c = _lib.vkEnumerateInstanceExtensionProperties
vkEnumerateInstanceExtensionProperties_c.restype = PFN_vkEnumerateInstanceExtensionProperties._restype_
vkEnumerateInstanceExtensionProperties_c.argtypes = PFN_vkEnumerateInstanceExtensionProperties._argtypes_

vkEnumerateInstanceLayerProperties_c = _lib.vkEnumerateInstanceLayerProperties
vkEnumerateInstanceLayerProperties_c.restype = PFN_vkEnumerateInstanceLayerProperties._restype_
vkEnumerateInstanceLayerProperties_c.argtypes = PFN_vkEnumerateInstanceLayerProperties._argtypes_

vkEnumerateInstanceVersion_c = _lib.vkEnumerateInstanceVersion
vkEnumerateInstanceVersion_c.restype = PFN_vkEnumerateInstanceVersion._restype_
vkEnumerateInstanceVersion_c.argtypes = PFN_vkEnumerateInstanceVersion._argtypes_

def check(result, cmd):
    if result != VkResult.VK_SUCCESS:
        raise RuntimeError(f"Vulkan commands {cmd} failed execution. Error Code: {result}")

def vkCreateInstance(create_info, allocation_callback):

    _raw = VkInstance()
    check(
        vkCreateInstance_c(byref(create_info), allocation_callback, byref(_raw)),
        "vkCreateInstnace"
    )
    return _raw

def vkEnumerateInstanceExtensionProperties(layer_name=None):
    _count = c_uint32(0)

    while True:
        check(
            vkEnumerateInstanceExtensionProperties_c(layer_name, byref(_count), None),
            "vkEnumerateInstanceExtensionProperties"
        )

        _items = (VkExtensionProperties * _count.value)()
        result = vkEnumerateInstanceExtensionProperties_c(
            layer_name, byref(_count), _items
        )

        if result == VkResult.VK_INCOMPLETE:
            continue

        check(result, "vkEnumerateInstanceExtensionProperties")

        out = [e.extensionName.decode() for e in _items]

        return list(out[:_count.value])


def vkEnumerateInstanceLayerProperties():
    _count = c_uint32(0)

    while True:
        check(
            vkEnumerateInstanceLayerProperties_c(byref(_count), None),
            "vkEnumerateInstanceLayerProperties"
        )

        _items = (VkLayerProperties * _count.value)()
        result = vkEnumerateInstanceLayerProperties_c(byref(_count), _items)

        if result == VkResult.VK_INCOMPLETE:
            continue

        check(result, "vkEnumerateInstanceLayerProperties")

        out = [i.layerName.decode() for i in _items]

        return list(out[:_count.value])


def vkEnumerateInstanceVersion():
    _version = c_uint32(0)

    check(
        vkEnumerateInstanceVersion_c(byref(_version)),
        "vkEnumerateInstanceVersion"
    )

    return _version.value
