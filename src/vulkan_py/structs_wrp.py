
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from ctypes import *
from ctypes import _Pointer

from . import types as _t
from .enums import *
from .handles import *


def _is_raw(value):
    """Already a ctypes pointer / address / None: hand it to ctypes untouched."""
    return value is None or isinstance(value, (int, c_void_p, c_char_p, _Pointer))


def _is_struct(value):
    return isinstance(value, (Structure, Union))


def _items(value):
    return list(value)


def _c_pnext(value, extra):
    if isinstance(value, (list, tuple)):
        chain = list(value)
        for a, b in zip(chain, chain[1:]):
            a.pNext = cast(pointer(b), c_void_p)
        return (cast(pointer(chain[0]), c_void_p) if chain else None), None, chain
    if _is_struct(value):
        return cast(pointer(value), c_void_p), None, value
    return value, None, None


def _c_str(value, extra):
    if isinstance(value, str):
        value = value.encode()
    return value, None, value


def _c_strs(value, extra):
    if _is_raw(value):
        return value, None, None
    encoded = [s.encode() if isinstance(s, str) else s for s in value]
    n = len(encoded)
    arr = (c_char_p * n)(*encoded)
    return (cast(arr, POINTER(c_char_p)) if n else None), n, arr


def _c_arr(value, elem):
    if _is_raw(value):
        return value, None, None
    if isinstance(value, Array):
        arr, items = value, None
    else:
        items = _items(value)
        arr = (elem * len(items))(*items)
    n = len(arr)
    return (cast(arr, POINTER(elem)) if n else None), n, (arr, items)


def _c_ptrs(value, elem):
    if _is_raw(value):
        return value, None, None
    items = _items(value)
    n = len(items)
    arr = (POINTER(elem) * n)(*[cast(pointer(x), POINTER(elem)) for x in items])
    return (cast(arr, POINTER(POINTER(elem))) if n else None), n, (arr, items)


def _buffer(value, what):
    try:
        data = bytes(memoryview(value))
    except TypeError:
        raise TypeError(f"{what}: expected a bytes-like object, got {type(value).__name__}") from None
    return data


def _c_bytes(value, extra):
    if _is_raw(value):
        return value, None, None
    data = _buffer(value, "void* member")
    n = len(data)
    buf = (c_char * n).from_buffer_copy(data)
    return (cast(buf, c_void_p) if n else None), n, buf


def _c_words(value, extra):
    """SPIR-V style: bytes-like (length multiple of 4) or a list of ints; the count member is in bytes."""
    if _is_raw(value):
        return value, None, None
    if isinstance(value, (list, tuple)):
        buf = (c_uint32 * len(value))(*value)
    else:
        data = _buffer(value, "code member")
        if len(data) % 4:
            raise ValueError(f"code size must be a multiple of 4 bytes, got {len(data)}")
        buf = (c_uint32 * (len(data) // 4)).from_buffer_copy(data)
    n = len(buf)
    return (cast(buf, POINTER(c_uint32)) if n else None), n * 4, buf


def _c_ref(value, elem):
    if _is_struct(value):
        return cast(pointer(value), POINTER(elem)), None, value
    return value, None, None


def _c_cb(value, pfn):
    if callable(value) and not isinstance(value, pfn):
        value = pfn(value)
    return value, None, value


_CONVERT = {
    "pnext": _c_pnext, "str": _c_str, "strs": _c_strs, "arr": _c_arr, "ptrs": _c_ptrs,
    "bytes": _c_bytes, "words": _c_words, "ref": _c_ref, "cb": _c_cb,
}


class _Wrapped:
    # member name -> (kind, count member or None, extra); filled in per struct below
    _spec_ = {}

    def __init__(self, *args, **kwargs):
        spec = self._spec_
        converted = {k: kwargs.pop(k) for k in [k for k in kwargs if k in spec]}
        super().__init__(*args, **kwargs)
        if converted:
            self._set_many(converted, kwargs)

    def __setattr__(self, name, value):
        if name in self._spec_:
            self._set_many({name: value}, {})
        else:
            super().__setattr__(name, value)

    def _set_many(self, items, explicit):
        keep = self.__dict__.setdefault("_keep", {})
        lengths = {}                                   # count member -> [(array member, length)]
        for name, value in items.items():
            kind, count, extra = self._spec_[name]
            ptr, length, held = _CONVERT[kind](value, extra)
            super().__setattr__(name, ptr)
            if held is None:
                keep.pop(name, None)
            else:
                keep[name] = held
            if count is not None and length is not None:
                lengths.setdefault(count, []).append((name, length))
        for count, entries in lengths.items():
            n = entries[0][1]
            if any(length != n for _, length in entries):
                names = ", ".join(f"{name} ({length})" for name, length in entries)
                raise ValueError(f"{type(self).__name__}: {names} must all have the same length (they share '{count}')")
            if count in explicit and explicit[count] != n:
                raise ValueError(f"{type(self).__name__}: {count}={explicit[count]} does not match the {n} item(s) given")
            super().__setattr__(count, n)



class VkBaseOutStructure(_Wrapped, _t.VkBaseOutStructure):
    _spec_ = {
        'pNext': ('ref', None, _t.VkBaseOutStructure),
    }

class VkBaseInStructure(_Wrapped, _t.VkBaseInStructure):
    _spec_ = {
        'pNext': ('ref', None, _t.VkBaseInStructure),
    }

VkOffset2D = _t.VkOffset2D
VkOffset3D = _t.VkOffset3D
VkExtent2D = _t.VkExtent2D
VkExtent3D = _t.VkExtent3D
VkViewport = _t.VkViewport
VkRect2D = _t.VkRect2D
VkClearRect = _t.VkClearRect
VkComponentMapping = _t.VkComponentMapping
VkPhysicalDeviceProperties = _t.VkPhysicalDeviceProperties
VkExtensionProperties = _t.VkExtensionProperties
VkLayerProperties = _t.VkLayerProperties
class VkApplicationInfo(_Wrapped, _t.VkApplicationInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pApplicationName': ('str', None, None),
        'pEngineName': ('str', None, None),
    }

class VkAllocationCallbacks(_Wrapped, _t.VkAllocationCallbacks):
    _spec_ = {
        'pfnAllocation': ('cb', None, _t.PFN_vkAllocationFunction),
        'pfnReallocation': ('cb', None, _t.PFN_vkReallocationFunction),
        'pfnFree': ('cb', None, _t.PFN_vkFreeFunction),
        'pfnInternalAllocation': ('cb', None, _t.PFN_vkInternalAllocationNotification),
        'pfnInternalFree': ('cb', None, _t.PFN_vkInternalFreeNotification),
    }

class VkDeviceQueueCreateInfo(_Wrapped, _t.VkDeviceQueueCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pQueuePriorities': ('arr', 'queueCount', c_float),
    }

class VkDeviceCreateInfo(_Wrapped, _t.VkDeviceCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pQueueCreateInfos': ('arr', 'queueCreateInfoCount', _t.VkDeviceQueueCreateInfo),
        'ppEnabledLayerNames': ('strs', 'enabledLayerCount', None),
        'ppEnabledExtensionNames': ('strs', 'enabledExtensionCount', None),
        'pEnabledFeatures': ('ref', None, _t.VkPhysicalDeviceFeatures),
    }

class VkInstanceCreateInfo(_Wrapped, _t.VkInstanceCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pApplicationInfo': ('ref', None, _t.VkApplicationInfo),
        'ppEnabledLayerNames': ('strs', 'enabledLayerCount', None),
        'ppEnabledExtensionNames': ('strs', 'enabledExtensionCount', None),
    }

VkQueueFamilyProperties = _t.VkQueueFamilyProperties
VkPhysicalDeviceMemoryProperties = _t.VkPhysicalDeviceMemoryProperties
class VkMemoryAllocateInfo(_Wrapped, _t.VkMemoryAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryRequirements = _t.VkMemoryRequirements
VkSparseImageFormatProperties = _t.VkSparseImageFormatProperties
VkSparseImageMemoryRequirements = _t.VkSparseImageMemoryRequirements
VkMemoryType = _t.VkMemoryType
VkMemoryHeap = _t.VkMemoryHeap
class VkMappedMemoryRange(_Wrapped, _t.VkMappedMemoryRange):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkFormatProperties = _t.VkFormatProperties
VkImageFormatProperties = _t.VkImageFormatProperties
VkDescriptorBufferInfo = _t.VkDescriptorBufferInfo
VkDescriptorImageInfo = _t.VkDescriptorImageInfo
class VkWriteDescriptorSet(_Wrapped, _t.VkWriteDescriptorSet):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pImageInfo': ('arr', 'descriptorCount', _t.VkDescriptorImageInfo),
        'pBufferInfo': ('arr', 'descriptorCount', _t.VkDescriptorBufferInfo),
        'pTexelBufferView': ('arr', 'descriptorCount', VkBufferView),
    }

class VkCopyDescriptorSet(_Wrapped, _t.VkCopyDescriptorSet):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferUsageFlags2CreateInfo(_Wrapped, _t.VkBufferUsageFlags2CreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferUsageFlags2CreateInfoKHR = _t.VkBufferUsageFlags2CreateInfoKHR
class VkBufferCreateInfo(_Wrapped, _t.VkBufferCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pQueueFamilyIndices': ('arr', 'queueFamilyIndexCount', c_uint32),
    }

class VkBufferViewCreateInfo(_Wrapped, _t.VkBufferViewCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageSubresource = _t.VkImageSubresource
VkImageSubresourceLayers = _t.VkImageSubresourceLayers
VkImageSubresourceRange = _t.VkImageSubresourceRange
class VkMemoryBarrier(_Wrapped, _t.VkMemoryBarrier):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferMemoryBarrier(_Wrapped, _t.VkBufferMemoryBarrier):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageMemoryBarrier(_Wrapped, _t.VkImageMemoryBarrier):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageCreateInfo(_Wrapped, _t.VkImageCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pQueueFamilyIndices': ('arr', 'queueFamilyIndexCount', c_uint32),
    }

class VkImageCreateFlags2CreateInfoKHR(_Wrapped, _t.VkImageCreateFlags2CreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageUsageFlags2CreateInfoKHR(_Wrapped, _t.VkImageUsageFlags2CreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSubresourceLayout = _t.VkSubresourceLayout
class VkImageViewCreateInfo(_Wrapped, _t.VkImageViewCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferCopy = _t.VkBufferCopy
VkSparseMemoryBind = _t.VkSparseMemoryBind
VkSparseImageMemoryBind = _t.VkSparseImageMemoryBind
class VkSparseBufferMemoryBindInfo(_Wrapped, _t.VkSparseBufferMemoryBindInfo):
    _spec_ = {
        'pBinds': ('arr', 'bindCount', _t.VkSparseMemoryBind),
    }

class VkSparseImageOpaqueMemoryBindInfo(_Wrapped, _t.VkSparseImageOpaqueMemoryBindInfo):
    _spec_ = {
        'pBinds': ('arr', 'bindCount', _t.VkSparseMemoryBind),
    }

class VkSparseImageMemoryBindInfo(_Wrapped, _t.VkSparseImageMemoryBindInfo):
    _spec_ = {
        'pBinds': ('arr', 'bindCount', _t.VkSparseImageMemoryBind),
    }

class VkBindSparseInfo(_Wrapped, _t.VkBindSparseInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphores': ('arr', 'waitSemaphoreCount', VkSemaphore),
        'pBufferBinds': ('arr', 'bufferBindCount', _t.VkSparseBufferMemoryBindInfo),
        'pImageOpaqueBinds': ('arr', 'imageOpaqueBindCount', _t.VkSparseImageOpaqueMemoryBindInfo),
        'pImageBinds': ('arr', 'imageBindCount', _t.VkSparseImageMemoryBindInfo),
        'pSignalSemaphores': ('arr', 'signalSemaphoreCount', VkSemaphore),
    }

VkImageCopy = _t.VkImageCopy
VkImageBlit = _t.VkImageBlit
VkBufferImageCopy = _t.VkBufferImageCopy
VkStridedDeviceAddressRangeKHR = _t.VkStridedDeviceAddressRangeKHR
VkCopyMemoryIndirectCommandKHR = _t.VkCopyMemoryIndirectCommandKHR
VkCopyMemoryIndirectCommandNV = _t.VkCopyMemoryIndirectCommandNV
class VkCopyMemoryIndirectInfoKHR(_Wrapped, _t.VkCopyMemoryIndirectInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkCopyMemoryToImageIndirectCommandKHR = _t.VkCopyMemoryToImageIndirectCommandKHR
VkCopyMemoryToImageIndirectCommandNV = _t.VkCopyMemoryToImageIndirectCommandNV
class VkCopyMemoryToImageIndirectInfoKHR(_Wrapped, _t.VkCopyMemoryToImageIndirectInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pImageSubresources': ('arr', 'copyCount', _t.VkImageSubresourceLayers),
    }

VkImageResolve = _t.VkImageResolve
class VkShaderModuleCreateInfo(_Wrapped, _t.VkShaderModuleCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCode': ('words', 'codeSize', None),
    }

class VkDescriptorSetLayoutBinding(_Wrapped, _t.VkDescriptorSetLayoutBinding):
    _spec_ = {
        'pImmutableSamplers': ('arr', 'descriptorCount', VkSampler),
    }

class VkDescriptorSetLayoutCreateInfo(_Wrapped, _t.VkDescriptorSetLayoutCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pBindings': ('arr', 'bindingCount', _t.VkDescriptorSetLayoutBinding),
    }

VkDescriptorPoolSize = _t.VkDescriptorPoolSize
class VkDescriptorPoolCreateInfo(_Wrapped, _t.VkDescriptorPoolCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPoolSizes': ('arr', 'poolSizeCount', _t.VkDescriptorPoolSize),
    }

class VkDescriptorSetAllocateInfo(_Wrapped, _t.VkDescriptorSetAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSetLayouts': ('arr', 'descriptorSetCount', VkDescriptorSetLayout),
    }

VkSpecializationMapEntry = _t.VkSpecializationMapEntry
class VkSpecializationInfo(_Wrapped, _t.VkSpecializationInfo):
    _spec_ = {
        'pMapEntries': ('arr', 'mapEntryCount', _t.VkSpecializationMapEntry),
        'pData': ('bytes', 'dataSize', None),
    }

class VkPipelineShaderStageCreateInfo(_Wrapped, _t.VkPipelineShaderStageCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pName': ('str', None, None),
        'pSpecializationInfo': ('ref', None, _t.VkSpecializationInfo),
    }

class VkComputePipelineCreateInfo(_Wrapped, _t.VkComputePipelineCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkComputePipelineIndirectBufferInfoNV(_Wrapped, _t.VkComputePipelineIndirectBufferInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineCreateFlags2CreateInfo(_Wrapped, _t.VkPipelineCreateFlags2CreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineCreateFlags2CreateInfoKHR = _t.VkPipelineCreateFlags2CreateInfoKHR
VkVertexInputBindingDescription = _t.VkVertexInputBindingDescription
VkVertexInputAttributeDescription = _t.VkVertexInputAttributeDescription
class VkPipelineVertexInputStateCreateInfo(_Wrapped, _t.VkPipelineVertexInputStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVertexBindingDescriptions': ('arr', 'vertexBindingDescriptionCount', _t.VkVertexInputBindingDescription),
        'pVertexAttributeDescriptions': ('arr', 'vertexAttributeDescriptionCount', _t.VkVertexInputAttributeDescription),
    }

class VkPipelineInputAssemblyStateCreateInfo(_Wrapped, _t.VkPipelineInputAssemblyStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineTessellationStateCreateInfo(_Wrapped, _t.VkPipelineTessellationStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineViewportStateCreateInfo(_Wrapped, _t.VkPipelineViewportStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewports': ('arr', 'viewportCount', _t.VkViewport),
        'pScissors': ('arr', 'scissorCount', _t.VkRect2D),
    }

class VkPipelineRasterizationStateCreateInfo(_Wrapped, _t.VkPipelineRasterizationStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineMultisampleStateCreateInfo(_Wrapped, _t.VkPipelineMultisampleStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSampleMask': ('arr', None, c_uint32),
    }

VkPipelineColorBlendAttachmentState = _t.VkPipelineColorBlendAttachmentState
class VkPipelineColorBlendStateCreateInfo(_Wrapped, _t.VkPipelineColorBlendStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachments': ('arr', 'attachmentCount', _t.VkPipelineColorBlendAttachmentState),
    }

class VkPipelineDynamicStateCreateInfo(_Wrapped, _t.VkPipelineDynamicStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDynamicStates': ('arr', 'dynamicStateCount', c_int32),
    }

VkStencilOpState = _t.VkStencilOpState
class VkPipelineDepthStencilStateCreateInfo(_Wrapped, _t.VkPipelineDepthStencilStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGraphicsPipelineCreateInfo(_Wrapped, _t.VkGraphicsPipelineCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStages': ('arr', 'stageCount', _t.VkPipelineShaderStageCreateInfo),
        'pVertexInputState': ('ref', None, _t.VkPipelineVertexInputStateCreateInfo),
        'pInputAssemblyState': ('ref', None, _t.VkPipelineInputAssemblyStateCreateInfo),
        'pTessellationState': ('ref', None, _t.VkPipelineTessellationStateCreateInfo),
        'pViewportState': ('ref', None, _t.VkPipelineViewportStateCreateInfo),
        'pRasterizationState': ('ref', None, _t.VkPipelineRasterizationStateCreateInfo),
        'pMultisampleState': ('ref', None, _t.VkPipelineMultisampleStateCreateInfo),
        'pDepthStencilState': ('ref', None, _t.VkPipelineDepthStencilStateCreateInfo),
        'pColorBlendState': ('ref', None, _t.VkPipelineColorBlendStateCreateInfo),
        'pDynamicState': ('ref', None, _t.VkPipelineDynamicStateCreateInfo),
    }

class VkPipelineCacheCreateInfo(_Wrapped, _t.VkPipelineCacheCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pInitialData': ('bytes', 'initialDataSize', None),
    }

VkPipelineCacheHeaderVersionOne = _t.VkPipelineCacheHeaderVersionOne
VkPipelineCacheStageValidationIndexEntry = _t.VkPipelineCacheStageValidationIndexEntry
VkPipelineCacheSafetyCriticalIndexEntry = _t.VkPipelineCacheSafetyCriticalIndexEntry
VkPipelineCacheHeaderVersionSafetyCriticalOne = _t.VkPipelineCacheHeaderVersionSafetyCriticalOne
VkPipelineCacheHeaderVersionDataGraphQCOM = _t.VkPipelineCacheHeaderVersionDataGraphQCOM
VkPushConstantRange = _t.VkPushConstantRange
class VkPipelineBinaryCreateInfoKHR(_Wrapped, _t.VkPipelineBinaryCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pKeysAndDataInfo': ('ref', None, _t.VkPipelineBinaryKeysAndDataKHR),
        'pPipelineCreateInfo': ('ref', None, _t.VkPipelineCreateInfoKHR),
    }

class VkPipelineBinaryHandlesInfoKHR(_Wrapped, _t.VkPipelineBinaryHandlesInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPipelineBinaries': ('arr', 'pipelineBinaryCount', VkPipelineBinaryKHR),
    }

class VkPipelineBinaryDataKHR(_Wrapped, _t.VkPipelineBinaryDataKHR):
    _spec_ = {
        'pData': ('bytes', 'dataSize', None),
    }

class VkPipelineBinaryKeysAndDataKHR(_Wrapped, _t.VkPipelineBinaryKeysAndDataKHR):
    _spec_ = {
        'pPipelineBinaryKeys': ('arr', 'binaryCount', _t.VkPipelineBinaryKeyKHR),
        'pPipelineBinaryData': ('arr', 'binaryCount', _t.VkPipelineBinaryDataKHR),
    }

class VkPipelineBinaryKeyKHR(_Wrapped, _t.VkPipelineBinaryKeyKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineBinaryInfoKHR(_Wrapped, _t.VkPipelineBinaryInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPipelineBinaries': ('arr', 'binaryCount', VkPipelineBinaryKHR),
    }

class VkReleaseCapturedPipelineDataInfoKHR(_Wrapped, _t.VkReleaseCapturedPipelineDataInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineBinaryDataInfoKHR(_Wrapped, _t.VkPipelineBinaryDataInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineCreateInfoKHR(_Wrapped, _t.VkPipelineCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineLayoutCreateInfo(_Wrapped, _t.VkPipelineLayoutCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSetLayouts': ('arr', 'setLayoutCount', VkDescriptorSetLayout),
        'pPushConstantRanges': ('arr', 'pushConstantRangeCount', _t.VkPushConstantRange),
    }

class VkSamplerCreateInfo(_Wrapped, _t.VkSamplerCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandPoolCreateInfo(_Wrapped, _t.VkCommandPoolCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferAllocateInfo(_Wrapped, _t.VkCommandBufferAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferInheritanceInfo(_Wrapped, _t.VkCommandBufferInheritanceInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferBeginInfo(_Wrapped, _t.VkCommandBufferBeginInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pInheritanceInfo': ('ref', None, _t.VkCommandBufferInheritanceInfo),
    }

class VkRenderPassBeginInfo(_Wrapped, _t.VkRenderPassBeginInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pClearValues': ('arr', 'clearValueCount', _t.VkClearValue),
    }

VkClearColorValue = _t.VkClearColorValue
VkClearDepthStencilValue = _t.VkClearDepthStencilValue
VkClearValue = _t.VkClearValue
VkClearAttachment = _t.VkClearAttachment
VkAttachmentDescription = _t.VkAttachmentDescription
VkAttachmentReference = _t.VkAttachmentReference
class VkSubpassDescription(_Wrapped, _t.VkSubpassDescription):
    _spec_ = {
        'pInputAttachments': ('arr', 'inputAttachmentCount', _t.VkAttachmentReference),
        'pColorAttachments': ('arr', 'colorAttachmentCount', _t.VkAttachmentReference),
        'pResolveAttachments': ('arr', 'colorAttachmentCount', _t.VkAttachmentReference),
        'pDepthStencilAttachment': ('ref', None, _t.VkAttachmentReference),
        'pPreserveAttachments': ('arr', 'preserveAttachmentCount', c_uint32),
    }

VkSubpassDependency = _t.VkSubpassDependency
class VkRenderPassCreateInfo(_Wrapped, _t.VkRenderPassCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachments': ('arr', 'attachmentCount', _t.VkAttachmentDescription),
        'pSubpasses': ('arr', 'subpassCount', _t.VkSubpassDescription),
        'pDependencies': ('arr', 'dependencyCount', _t.VkSubpassDependency),
    }

class VkEventCreateInfo(_Wrapped, _t.VkEventCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFenceCreateInfo(_Wrapped, _t.VkFenceCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceFeatures = _t.VkPhysicalDeviceFeatures
VkPhysicalDeviceSparseProperties = _t.VkPhysicalDeviceSparseProperties
VkPhysicalDeviceLimits = _t.VkPhysicalDeviceLimits
class VkSemaphoreCreateInfo(_Wrapped, _t.VkSemaphoreCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueryPoolCreateInfo(_Wrapped, _t.VkQueryPoolCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFramebufferCreateInfo(_Wrapped, _t.VkFramebufferCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachments': ('arr', 'attachmentCount', VkImageView),
    }

VkDrawIndirectCommand = _t.VkDrawIndirectCommand
VkDrawIndexedIndirectCommand = _t.VkDrawIndexedIndirectCommand
VkDispatchIndirectCommand = _t.VkDispatchIndirectCommand
VkMultiDrawInfoEXT = _t.VkMultiDrawInfoEXT
VkMultiDrawIndexedInfoEXT = _t.VkMultiDrawIndexedInfoEXT
class VkSubmitInfo(_Wrapped, _t.VkSubmitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphores': ('arr', 'waitSemaphoreCount', VkSemaphore),
        'pWaitDstStageMask': ('arr', 'waitSemaphoreCount', c_uint32),
        'pCommandBuffers': ('arr', 'commandBufferCount', VkCommandBuffer),
        'pSignalSemaphores': ('arr', 'signalSemaphoreCount', VkSemaphore),
    }

class VkDisplayPropertiesKHR(_Wrapped, _t.VkDisplayPropertiesKHR):
    _spec_ = {
        'displayName': ('str', None, None),
    }

VkDisplayPlanePropertiesKHR = _t.VkDisplayPlanePropertiesKHR
VkDisplayModeParametersKHR = _t.VkDisplayModeParametersKHR
VkDisplayModePropertiesKHR = _t.VkDisplayModePropertiesKHR
class VkDisplayModeCreateInfoKHR(_Wrapped, _t.VkDisplayModeCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDisplayPlaneCapabilitiesKHR = _t.VkDisplayPlaneCapabilitiesKHR
class VkDisplaySurfaceCreateInfoKHR(_Wrapped, _t.VkDisplaySurfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplaySurfaceStereoCreateInfoNV(_Wrapped, _t.VkDisplaySurfaceStereoCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayPresentInfoKHR(_Wrapped, _t.VkDisplayPresentInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSurfaceCapabilitiesKHR = _t.VkSurfaceCapabilitiesKHR
class VkAndroidSurfaceCreateInfoKHR(_Wrapped, _t.VkAndroidSurfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkViSurfaceCreateInfoNN(_Wrapped, _t.VkViSurfaceCreateInfoNN):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkWaylandSurfaceCreateInfoKHR(_Wrapped, _t.VkWaylandSurfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkUbmSurfaceCreateInfoSEC(_Wrapped, _t.VkUbmSurfaceCreateInfoSEC):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkWin32SurfaceCreateInfoKHR(_Wrapped, _t.VkWin32SurfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkXlibSurfaceCreateInfoKHR(_Wrapped, _t.VkXlibSurfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkXcbSurfaceCreateInfoKHR(_Wrapped, _t.VkXcbSurfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDirectFBSurfaceCreateInfoEXT(_Wrapped, _t.VkDirectFBSurfaceCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImagePipeSurfaceCreateInfoFUCHSIA(_Wrapped, _t.VkImagePipeSurfaceCreateInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkStreamDescriptorSurfaceCreateInfoGGP(_Wrapped, _t.VkStreamDescriptorSurfaceCreateInfoGGP):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkScreenSurfaceCreateInfoQNX(_Wrapped, _t.VkScreenSurfaceCreateInfoQNX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSurfaceFormatKHR = _t.VkSurfaceFormatKHR
class VkSwapchainCreateInfoKHR(_Wrapped, _t.VkSwapchainCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pQueueFamilyIndices': ('arr', 'queueFamilyIndexCount', c_uint32),
    }

class VkPresentInfoKHR(_Wrapped, _t.VkPresentInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphores': ('arr', 'waitSemaphoreCount', VkSemaphore),
        'pSwapchains': ('arr', 'swapchainCount', VkSwapchainKHR),
        'pImageIndices': ('arr', 'swapchainCount', c_uint32),
        'pResults': ('arr', 'swapchainCount', c_int32),
    }

class VkDebugReportCallbackCreateInfoEXT(_Wrapped, _t.VkDebugReportCallbackCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pfnCallback': ('cb', None, _t.PFN_vkDebugReportCallbackEXT),
    }

class VkValidationFlagsEXT(_Wrapped, _t.VkValidationFlagsEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDisabledValidationChecks': ('arr', 'disabledValidationCheckCount', c_int32),
    }

class VkValidationFeaturesEXT(_Wrapped, _t.VkValidationFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pEnabledValidationFeatures': ('arr', 'enabledValidationFeatureCount', c_int32),
        'pDisabledValidationFeatures': ('arr', 'disabledValidationFeatureCount', c_int32),
    }

class VkLayerSettingsCreateInfoEXT(_Wrapped, _t.VkLayerSettingsCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSettings': ('arr', 'settingCount', _t.VkLayerSettingEXT),
    }

class VkLayerSettingEXT(_Wrapped, _t.VkLayerSettingEXT):
    _spec_ = {
        'pLayerName': ('str', None, None),
        'pSettingName': ('str', None, None),
    }

class VkApplicationParametersEXT(_Wrapped, _t.VkApplicationParametersEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRasterizationStateRasterizationOrderAMD(_Wrapped, _t.VkPipelineRasterizationStateRasterizationOrderAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDebugMarkerObjectNameInfoEXT(_Wrapped, _t.VkDebugMarkerObjectNameInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pObjectName': ('str', None, None),
    }

class VkDebugMarkerObjectTagInfoEXT(_Wrapped, _t.VkDebugMarkerObjectTagInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTag': ('bytes', 'tagSize', None),
    }

class VkDebugMarkerMarkerInfoEXT(_Wrapped, _t.VkDebugMarkerMarkerInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMarkerName': ('str', None, None),
    }

class VkDedicatedAllocationImageCreateInfoNV(_Wrapped, _t.VkDedicatedAllocationImageCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDedicatedAllocationBufferCreateInfoNV(_Wrapped, _t.VkDedicatedAllocationBufferCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDedicatedAllocationMemoryAllocateInfoNV(_Wrapped, _t.VkDedicatedAllocationMemoryAllocateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalImageFormatPropertiesNV = _t.VkExternalImageFormatPropertiesNV
class VkExternalMemoryImageCreateInfoNV(_Wrapped, _t.VkExternalMemoryImageCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMemoryAllocateInfoNV(_Wrapped, _t.VkExportMemoryAllocateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMemoryWin32HandleInfoNV(_Wrapped, _t.VkImportMemoryWin32HandleInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMemoryWin32HandleInfoNV(_Wrapped, _t.VkExportMemoryWin32HandleInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMemorySciBufInfoNV(_Wrapped, _t.VkExportMemorySciBufInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMemorySciBufInfoNV(_Wrapped, _t.VkImportMemorySciBufInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetSciBufInfoNV(_Wrapped, _t.VkMemoryGetSciBufInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemorySciBufPropertiesNV(_Wrapped, _t.VkMemorySciBufPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalMemorySciBufFeaturesNV(_Wrapped, _t.VkPhysicalDeviceExternalMemorySciBufFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceExternalSciBufFeaturesNV = _t.VkPhysicalDeviceExternalSciBufFeaturesNV
class VkWin32KeyedMutexAcquireReleaseInfoNV(_Wrapped, _t.VkWin32KeyedMutexAcquireReleaseInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAcquireSyncs': ('arr', 'acquireCount', VkDeviceMemory),
        'pAcquireKeys': ('arr', 'acquireCount', c_uint64),
        'pAcquireTimeoutMilliseconds': ('arr', 'acquireCount', c_uint32),
        'pReleaseSyncs': ('arr', 'releaseCount', VkDeviceMemory),
        'pReleaseKeys': ('arr', 'releaseCount', c_uint64),
    }

class VkPhysicalDeviceDeviceGeneratedCommandsFeaturesNV(_Wrapped, _t.VkPhysicalDeviceDeviceGeneratedCommandsFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPushConstantBankInfoNV(_Wrapped, _t.VkPushConstantBankInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePushConstantBankFeaturesNV(_Wrapped, _t.VkPhysicalDevicePushConstantBankFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePushConstantBankPropertiesNV(_Wrapped, _t.VkPhysicalDevicePushConstantBankPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDeviceGeneratedCommandsComputeFeaturesNV(_Wrapped, _t.VkPhysicalDeviceDeviceGeneratedCommandsComputeFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDevicePrivateDataCreateInfo(_Wrapped, _t.VkDevicePrivateDataCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDevicePrivateDataCreateInfoEXT = _t.VkDevicePrivateDataCreateInfoEXT
class VkPrivateDataSlotCreateInfo(_Wrapped, _t.VkPrivateDataSlotCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPrivateDataSlotCreateInfoEXT = _t.VkPrivateDataSlotCreateInfoEXT
class VkPhysicalDevicePrivateDataFeatures(_Wrapped, _t.VkPhysicalDevicePrivateDataFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePrivateDataFeaturesEXT = _t.VkPhysicalDevicePrivateDataFeaturesEXT
class VkPhysicalDevicePrivateDataBaseHandleFeaturesNV(_Wrapped, _t.VkPhysicalDevicePrivateDataBaseHandleFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDeviceGeneratedCommandsPropertiesNV(_Wrapped, _t.VkPhysicalDeviceDeviceGeneratedCommandsPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceClusterAccelerationStructureFeaturesNV(_Wrapped, _t.VkPhysicalDeviceClusterAccelerationStructureFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceClusterAccelerationStructurePropertiesNV(_Wrapped, _t.VkPhysicalDeviceClusterAccelerationStructurePropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkStridedDeviceAddressNV = _t.VkStridedDeviceAddressNV
class VkRayTracingPipelineClusterAccelerationStructureCreateInfoNV(_Wrapped, _t.VkRayTracingPipelineClusterAccelerationStructureCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV = _t.VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV
VkClusterAccelerationStructureMoveObjectsInfoNV = _t.VkClusterAccelerationStructureMoveObjectsInfoNV
VkClusterAccelerationStructureBuildClustersBottomLevelInfoNV = _t.VkClusterAccelerationStructureBuildClustersBottomLevelInfoNV
VkClusterAccelerationStructureGetTemplateIndicesInfoNV = _t.VkClusterAccelerationStructureGetTemplateIndicesInfoNV
VkClusterAccelerationStructureBuildTriangleClusterInfoNV = _t.VkClusterAccelerationStructureBuildTriangleClusterInfoNV
VkClusterAccelerationStructureBuildTriangleClusterTemplateInfoNV = _t.VkClusterAccelerationStructureBuildTriangleClusterTemplateInfoNV
VkClusterAccelerationStructureInstantiateClusterInfoNV = _t.VkClusterAccelerationStructureInstantiateClusterInfoNV
class VkClusterAccelerationStructureClustersBottomLevelInputNV(_Wrapped, _t.VkClusterAccelerationStructureClustersBottomLevelInputNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkClusterAccelerationStructureTriangleClusterInputNV(_Wrapped, _t.VkClusterAccelerationStructureTriangleClusterInputNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkClusterAccelerationStructureMoveObjectsInputNV(_Wrapped, _t.VkClusterAccelerationStructureMoveObjectsInputNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkClusterAccelerationStructureOpInputNV = _t.VkClusterAccelerationStructureOpInputNV
class VkClusterAccelerationStructureInputInfoNV(_Wrapped, _t.VkClusterAccelerationStructureInputInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkClusterAccelerationStructureCommandsInfoNV(_Wrapped, _t.VkClusterAccelerationStructureCommandsInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultiDrawPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceMultiDrawPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGraphicsShaderGroupCreateInfoNV(_Wrapped, _t.VkGraphicsShaderGroupCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStages': ('arr', 'stageCount', _t.VkPipelineShaderStageCreateInfo),
        'pVertexInputState': ('ref', None, _t.VkPipelineVertexInputStateCreateInfo),
        'pTessellationState': ('ref', None, _t.VkPipelineTessellationStateCreateInfo),
    }

class VkGraphicsPipelineShaderGroupsCreateInfoNV(_Wrapped, _t.VkGraphicsPipelineShaderGroupsCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pGroups': ('arr', 'groupCount', _t.VkGraphicsShaderGroupCreateInfoNV),
        'pPipelines': ('arr', 'pipelineCount', VkPipeline),
    }

VkBindShaderGroupIndirectCommandNV = _t.VkBindShaderGroupIndirectCommandNV
VkBindIndexBufferIndirectCommandNV = _t.VkBindIndexBufferIndirectCommandNV
VkBindVertexBufferIndirectCommandNV = _t.VkBindVertexBufferIndirectCommandNV
VkSetStateFlagsIndirectCommandNV = _t.VkSetStateFlagsIndirectCommandNV
VkIndirectCommandsStreamNV = _t.VkIndirectCommandsStreamNV
class VkIndirectCommandsLayoutTokenNV(_Wrapped, _t.VkIndirectCommandsLayoutTokenNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pIndexTypes': ('arr', 'indexTypeCount', c_int32),
        'pIndexTypeValues': ('arr', 'indexTypeCount', c_uint32),
    }

class VkIndirectCommandsLayoutCreateInfoNV(_Wrapped, _t.VkIndirectCommandsLayoutCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTokens': ('arr', 'tokenCount', _t.VkIndirectCommandsLayoutTokenNV),
        'pStreamStrides': ('arr', 'streamCount', c_uint32),
    }

class VkGeneratedCommandsInfoNV(_Wrapped, _t.VkGeneratedCommandsInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStreams': ('arr', 'streamCount', _t.VkIndirectCommandsStreamNV),
    }

class VkGeneratedCommandsMemoryRequirementsInfoNV(_Wrapped, _t.VkGeneratedCommandsMemoryRequirementsInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineIndirectDeviceAddressInfoNV(_Wrapped, _t.VkPipelineIndirectDeviceAddressInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBindPipelineIndirectCommandNV = _t.VkBindPipelineIndirectCommandNV
class VkPhysicalDeviceFeatures2(_Wrapped, _t.VkPhysicalDeviceFeatures2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceFeatures2KHR = _t.VkPhysicalDeviceFeatures2KHR
class VkPhysicalDeviceProperties2(_Wrapped, _t.VkPhysicalDeviceProperties2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceProperties2KHR = _t.VkPhysicalDeviceProperties2KHR
class VkFormatProperties2(_Wrapped, _t.VkFormatProperties2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkFormatProperties2KHR = _t.VkFormatProperties2KHR
class VkImageFormatProperties2(_Wrapped, _t.VkImageFormatProperties2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageFormatProperties2KHR = _t.VkImageFormatProperties2KHR
class VkPhysicalDeviceImageFormatInfo2(_Wrapped, _t.VkPhysicalDeviceImageFormatInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceImageFormatInfo2KHR = _t.VkPhysicalDeviceImageFormatInfo2KHR
class VkQueueFamilyProperties2(_Wrapped, _t.VkQueueFamilyProperties2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkQueueFamilyProperties2KHR = _t.VkQueueFamilyProperties2KHR
class VkPhysicalDeviceMemoryProperties2(_Wrapped, _t.VkPhysicalDeviceMemoryProperties2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMemoryProperties2KHR = _t.VkPhysicalDeviceMemoryProperties2KHR
class VkSparseImageFormatProperties2(_Wrapped, _t.VkSparseImageFormatProperties2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSparseImageFormatProperties2KHR = _t.VkSparseImageFormatProperties2KHR
class VkPhysicalDeviceSparseImageFormatInfo2(_Wrapped, _t.VkPhysicalDeviceSparseImageFormatInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSparseImageFormatInfo2KHR = _t.VkPhysicalDeviceSparseImageFormatInfo2KHR
class VkPhysicalDevicePushDescriptorProperties(_Wrapped, _t.VkPhysicalDevicePushDescriptorProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePushDescriptorPropertiesKHR = _t.VkPhysicalDevicePushDescriptorPropertiesKHR
VkConformanceVersion = _t.VkConformanceVersion
VkConformanceVersionKHR = _t.VkConformanceVersionKHR
class VkPhysicalDeviceDriverProperties(_Wrapped, _t.VkPhysicalDeviceDriverProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDriverPropertiesKHR = _t.VkPhysicalDeviceDriverPropertiesKHR
class VkPresentRegionsKHR(_Wrapped, _t.VkPresentRegionsKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'swapchainCount', _t.VkPresentRegionKHR),
    }

class VkPresentRegionKHR(_Wrapped, _t.VkPresentRegionKHR):
    _spec_ = {
        'pRectangles': ('arr', 'rectangleCount', _t.VkRectLayerKHR),
    }

VkRectLayerKHR = _t.VkRectLayerKHR
class VkPhysicalDeviceVariablePointersFeatures(_Wrapped, _t.VkPhysicalDeviceVariablePointersFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceVariablePointersFeaturesKHR = _t.VkPhysicalDeviceVariablePointersFeaturesKHR
VkPhysicalDeviceVariablePointerFeaturesKHR = _t.VkPhysicalDeviceVariablePointerFeaturesKHR
VkPhysicalDeviceVariablePointerFeatures = _t.VkPhysicalDeviceVariablePointerFeatures
VkExternalMemoryProperties = _t.VkExternalMemoryProperties
VkExternalMemoryPropertiesKHR = _t.VkExternalMemoryPropertiesKHR
class VkPhysicalDeviceExternalImageFormatInfo(_Wrapped, _t.VkPhysicalDeviceExternalImageFormatInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceExternalImageFormatInfoKHR = _t.VkPhysicalDeviceExternalImageFormatInfoKHR
class VkExternalImageFormatProperties(_Wrapped, _t.VkExternalImageFormatProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalImageFormatPropertiesKHR = _t.VkExternalImageFormatPropertiesKHR
class VkPhysicalDeviceExternalBufferInfo(_Wrapped, _t.VkPhysicalDeviceExternalBufferInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceExternalBufferInfoKHR = _t.VkPhysicalDeviceExternalBufferInfoKHR
class VkExternalBufferProperties(_Wrapped, _t.VkExternalBufferProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalBufferPropertiesKHR = _t.VkExternalBufferPropertiesKHR
class VkPhysicalDeviceIDProperties(_Wrapped, _t.VkPhysicalDeviceIDProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceIDPropertiesKHR = _t.VkPhysicalDeviceIDPropertiesKHR
class VkExternalMemoryImageCreateInfo(_Wrapped, _t.VkExternalMemoryImageCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalMemoryImageCreateInfoKHR = _t.VkExternalMemoryImageCreateInfoKHR
class VkExternalMemoryBufferCreateInfo(_Wrapped, _t.VkExternalMemoryBufferCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalMemoryBufferCreateInfoKHR = _t.VkExternalMemoryBufferCreateInfoKHR
class VkExportMemoryAllocateInfo(_Wrapped, _t.VkExportMemoryAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExportMemoryAllocateInfoKHR = _t.VkExportMemoryAllocateInfoKHR
class VkImportMemoryWin32HandleInfoKHR(_Wrapped, _t.VkImportMemoryWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMemoryWin32HandleInfoKHR(_Wrapped, _t.VkExportMemoryWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMemoryZirconHandleInfoFUCHSIA(_Wrapped, _t.VkImportMemoryZirconHandleInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryZirconHandlePropertiesFUCHSIA(_Wrapped, _t.VkMemoryZirconHandlePropertiesFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetZirconHandleInfoFUCHSIA(_Wrapped, _t.VkMemoryGetZirconHandleInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryWin32HandlePropertiesKHR(_Wrapped, _t.VkMemoryWin32HandlePropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetWin32HandleInfoKHR(_Wrapped, _t.VkMemoryGetWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMemoryFdInfoKHR(_Wrapped, _t.VkImportMemoryFdInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryFdPropertiesKHR(_Wrapped, _t.VkMemoryFdPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetFdInfoKHR(_Wrapped, _t.VkMemoryGetFdInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkWin32KeyedMutexAcquireReleaseInfoKHR(_Wrapped, _t.VkWin32KeyedMutexAcquireReleaseInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAcquireSyncs': ('arr', 'acquireCount', VkDeviceMemory),
        'pAcquireKeys': ('arr', 'acquireCount', c_uint64),
        'pAcquireTimeouts': ('arr', 'acquireCount', c_uint32),
        'pReleaseSyncs': ('arr', 'releaseCount', VkDeviceMemory),
        'pReleaseKeys': ('arr', 'releaseCount', c_uint64),
    }

class VkImportMemoryMetalHandleInfoEXT(_Wrapped, _t.VkImportMemoryMetalHandleInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryMetalHandlePropertiesEXT(_Wrapped, _t.VkMemoryMetalHandlePropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetMetalHandleInfoEXT(_Wrapped, _t.VkMemoryGetMetalHandleInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalSemaphoreInfo(_Wrapped, _t.VkPhysicalDeviceExternalSemaphoreInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceExternalSemaphoreInfoKHR = _t.VkPhysicalDeviceExternalSemaphoreInfoKHR
class VkExternalSemaphoreProperties(_Wrapped, _t.VkExternalSemaphoreProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalSemaphorePropertiesKHR = _t.VkExternalSemaphorePropertiesKHR
class VkExportSemaphoreCreateInfo(_Wrapped, _t.VkExportSemaphoreCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExportSemaphoreCreateInfoKHR = _t.VkExportSemaphoreCreateInfoKHR
class VkImportSemaphoreWin32HandleInfoKHR(_Wrapped, _t.VkImportSemaphoreWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportSemaphoreWin32HandleInfoKHR(_Wrapped, _t.VkExportSemaphoreWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkD3D12FenceSubmitInfoKHR(_Wrapped, _t.VkD3D12FenceSubmitInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphoreValues': ('arr', 'waitSemaphoreValuesCount', c_uint64),
        'pSignalSemaphoreValues': ('arr', 'signalSemaphoreValuesCount', c_uint64),
    }

class VkSemaphoreGetWin32HandleInfoKHR(_Wrapped, _t.VkSemaphoreGetWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportSemaphoreFdInfoKHR(_Wrapped, _t.VkImportSemaphoreFdInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSemaphoreGetFdInfoKHR(_Wrapped, _t.VkSemaphoreGetFdInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportSemaphoreZirconHandleInfoFUCHSIA(_Wrapped, _t.VkImportSemaphoreZirconHandleInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSemaphoreGetZirconHandleInfoFUCHSIA(_Wrapped, _t.VkSemaphoreGetZirconHandleInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalFenceInfo(_Wrapped, _t.VkPhysicalDeviceExternalFenceInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceExternalFenceInfoKHR = _t.VkPhysicalDeviceExternalFenceInfoKHR
class VkExternalFenceProperties(_Wrapped, _t.VkExternalFenceProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExternalFencePropertiesKHR = _t.VkExternalFencePropertiesKHR
class VkExportFenceCreateInfo(_Wrapped, _t.VkExportFenceCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkExportFenceCreateInfoKHR = _t.VkExportFenceCreateInfoKHR
class VkImportFenceWin32HandleInfoKHR(_Wrapped, _t.VkImportFenceWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportFenceWin32HandleInfoKHR(_Wrapped, _t.VkExportFenceWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFenceGetWin32HandleInfoKHR(_Wrapped, _t.VkFenceGetWin32HandleInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportFenceFdInfoKHR(_Wrapped, _t.VkImportFenceFdInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFenceGetFdInfoKHR(_Wrapped, _t.VkFenceGetFdInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportFenceSciSyncInfoNV(_Wrapped, _t.VkExportFenceSciSyncInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportFenceSciSyncInfoNV(_Wrapped, _t.VkImportFenceSciSyncInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFenceGetSciSyncInfoNV(_Wrapped, _t.VkFenceGetSciSyncInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportSemaphoreSciSyncInfoNV(_Wrapped, _t.VkExportSemaphoreSciSyncInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportSemaphoreSciSyncInfoNV(_Wrapped, _t.VkImportSemaphoreSciSyncInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSemaphoreGetSciSyncInfoNV(_Wrapped, _t.VkSemaphoreGetSciSyncInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSciSyncAttributesInfoNV(_Wrapped, _t.VkSciSyncAttributesInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalSciSyncFeaturesNV(_Wrapped, _t.VkPhysicalDeviceExternalSciSyncFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalSciSync2FeaturesNV(_Wrapped, _t.VkPhysicalDeviceExternalSciSync2FeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSemaphoreSciSyncPoolCreateInfoNV(_Wrapped, _t.VkSemaphoreSciSyncPoolCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSemaphoreSciSyncCreateInfoNV(_Wrapped, _t.VkSemaphoreSciSyncCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceSemaphoreSciSyncPoolReservationCreateInfoNV(_Wrapped, _t.VkDeviceSemaphoreSciSyncPoolReservationCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultiviewFeatures(_Wrapped, _t.VkPhysicalDeviceMultiviewFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMultiviewFeaturesKHR = _t.VkPhysicalDeviceMultiviewFeaturesKHR
class VkPhysicalDeviceMultiviewProperties(_Wrapped, _t.VkPhysicalDeviceMultiviewProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMultiviewPropertiesKHR = _t.VkPhysicalDeviceMultiviewPropertiesKHR
class VkRenderPassMultiviewCreateInfo(_Wrapped, _t.VkRenderPassMultiviewCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewMasks': ('arr', 'subpassCount', c_uint32),
        'pViewOffsets': ('arr', 'dependencyCount', c_int32),
        'pCorrelationMasks': ('arr', 'correlationMaskCount', c_uint32),
    }

VkRenderPassMultiviewCreateInfoKHR = _t.VkRenderPassMultiviewCreateInfoKHR
class VkSurfaceCapabilities2EXT(_Wrapped, _t.VkSurfaceCapabilities2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayPowerInfoEXT(_Wrapped, _t.VkDisplayPowerInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceEventInfoEXT(_Wrapped, _t.VkDeviceEventInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayEventInfoEXT(_Wrapped, _t.VkDisplayEventInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainCounterCreateInfoEXT(_Wrapped, _t.VkSwapchainCounterCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceGroupProperties(_Wrapped, _t.VkPhysicalDeviceGroupProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceGroupPropertiesKHR = _t.VkPhysicalDeviceGroupPropertiesKHR
class VkMemoryAllocateFlagsInfo(_Wrapped, _t.VkMemoryAllocateFlagsInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryAllocateFlagsInfoKHR = _t.VkMemoryAllocateFlagsInfoKHR
class VkBindBufferMemoryInfo(_Wrapped, _t.VkBindBufferMemoryInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBindBufferMemoryInfoKHR = _t.VkBindBufferMemoryInfoKHR
class VkBindBufferMemoryDeviceGroupInfo(_Wrapped, _t.VkBindBufferMemoryDeviceGroupInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDeviceIndices': ('arr', 'deviceIndexCount', c_uint32),
    }

VkBindBufferMemoryDeviceGroupInfoKHR = _t.VkBindBufferMemoryDeviceGroupInfoKHR
class VkBindImageMemoryInfo(_Wrapped, _t.VkBindImageMemoryInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBindImageMemoryInfoKHR = _t.VkBindImageMemoryInfoKHR
class VkBindImageMemoryDeviceGroupInfo(_Wrapped, _t.VkBindImageMemoryDeviceGroupInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDeviceIndices': ('arr', 'deviceIndexCount', c_uint32),
        'pSplitInstanceBindRegions': ('arr', 'splitInstanceBindRegionCount', _t.VkRect2D),
    }

VkBindImageMemoryDeviceGroupInfoKHR = _t.VkBindImageMemoryDeviceGroupInfoKHR
class VkDeviceGroupRenderPassBeginInfo(_Wrapped, _t.VkDeviceGroupRenderPassBeginInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDeviceRenderAreas': ('arr', 'deviceRenderAreaCount', _t.VkRect2D),
    }

VkDeviceGroupRenderPassBeginInfoKHR = _t.VkDeviceGroupRenderPassBeginInfoKHR
class VkDeviceGroupCommandBufferBeginInfo(_Wrapped, _t.VkDeviceGroupCommandBufferBeginInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDeviceGroupCommandBufferBeginInfoKHR = _t.VkDeviceGroupCommandBufferBeginInfoKHR
class VkDeviceGroupSubmitInfo(_Wrapped, _t.VkDeviceGroupSubmitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphoreDeviceIndices': ('arr', 'waitSemaphoreCount', c_uint32),
        'pCommandBufferDeviceMasks': ('arr', 'commandBufferCount', c_uint32),
        'pSignalSemaphoreDeviceIndices': ('arr', 'signalSemaphoreCount', c_uint32),
    }

VkDeviceGroupSubmitInfoKHR = _t.VkDeviceGroupSubmitInfoKHR
class VkDeviceGroupBindSparseInfo(_Wrapped, _t.VkDeviceGroupBindSparseInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDeviceGroupBindSparseInfoKHR = _t.VkDeviceGroupBindSparseInfoKHR
class VkDeviceGroupPresentCapabilitiesKHR(_Wrapped, _t.VkDeviceGroupPresentCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageSwapchainCreateInfoKHR(_Wrapped, _t.VkImageSwapchainCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindImageMemorySwapchainInfoKHR(_Wrapped, _t.VkBindImageMemorySwapchainInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAcquireNextImageInfoKHR(_Wrapped, _t.VkAcquireNextImageInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceGroupPresentInfoKHR(_Wrapped, _t.VkDeviceGroupPresentInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDeviceMasks': ('arr', 'swapchainCount', c_uint32),
    }

class VkDeviceGroupDeviceCreateInfo(_Wrapped, _t.VkDeviceGroupDeviceCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPhysicalDevices': ('arr', 'physicalDeviceCount', VkPhysicalDevice),
    }

VkDeviceGroupDeviceCreateInfoKHR = _t.VkDeviceGroupDeviceCreateInfoKHR
class VkDeviceGroupSwapchainCreateInfoKHR(_Wrapped, _t.VkDeviceGroupSwapchainCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDescriptorUpdateTemplateEntry = _t.VkDescriptorUpdateTemplateEntry
VkDescriptorUpdateTemplateEntryKHR = _t.VkDescriptorUpdateTemplateEntryKHR
class VkDescriptorUpdateTemplateCreateInfo(_Wrapped, _t.VkDescriptorUpdateTemplateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDescriptorUpdateEntries': ('arr', 'descriptorUpdateEntryCount', _t.VkDescriptorUpdateTemplateEntry),
    }

VkDescriptorUpdateTemplateCreateInfoKHR = _t.VkDescriptorUpdateTemplateCreateInfoKHR
VkXYColorEXT = _t.VkXYColorEXT
class VkPhysicalDevicePresentIdFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePresentIdFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPresentIdKHR(_Wrapped, _t.VkPresentIdKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentIds': ('arr', 'swapchainCount', c_uint64),
    }

class VkPhysicalDevicePresentId2FeaturesKHR(_Wrapped, _t.VkPhysicalDevicePresentId2FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPresentId2KHR(_Wrapped, _t.VkPresentId2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentIds': ('arr', 'swapchainCount', c_uint64),
    }

class VkPresentWait2InfoKHR(_Wrapped, _t.VkPresentWait2InfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentWaitFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePresentWaitFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentWait2FeaturesKHR(_Wrapped, _t.VkPhysicalDevicePresentWait2FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentTimingFeaturesEXT(_Wrapped, _t.VkPhysicalDevicePresentTimingFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPresentTimingSurfaceCapabilitiesEXT(_Wrapped, _t.VkPresentTimingSurfaceCapabilitiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainTimingPropertiesEXT(_Wrapped, _t.VkSwapchainTimingPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainTimeDomainPropertiesEXT(_Wrapped, _t.VkSwapchainTimeDomainPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTimeDomains': ('arr', 'timeDomainCount', c_int32),
        'pTimeDomainIds': ('arr', 'timeDomainCount', c_uint64),
    }

VkPresentStageTimeEXT = _t.VkPresentStageTimeEXT
class VkPastPresentationTimingInfoEXT(_Wrapped, _t.VkPastPresentationTimingInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPastPresentationTimingPropertiesEXT(_Wrapped, _t.VkPastPresentationTimingPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentationTimings': ('arr', 'presentationTimingCount', _t.VkPastPresentationTimingEXT),
    }

class VkPastPresentationTimingEXT(_Wrapped, _t.VkPastPresentationTimingEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentStages': ('arr', 'presentStageCount', _t.VkPresentStageTimeEXT),
    }

class VkPresentTimingsInfoEXT(_Wrapped, _t.VkPresentTimingsInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTimingInfos': ('arr', 'swapchainCount', _t.VkPresentTimingInfoEXT),
    }

class VkPresentTimingInfoEXT(_Wrapped, _t.VkPresentTimingInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainCalibratedTimestampInfoEXT(_Wrapped, _t.VkSwapchainCalibratedTimestampInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkHdrMetadataEXT(_Wrapped, _t.VkHdrMetadataEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkHdrVividDynamicMetadataHUAWEI(_Wrapped, _t.VkHdrVividDynamicMetadataHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDynamicMetadata': ('bytes', 'dynamicMetadataSize', None),
    }

class VkHdrSmpteSt209450GOOGLE(_Wrapped, _t.VkHdrSmpteSt209450GOOGLE):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMetadata': ('bytes', 'metadataSize', None),
    }

class VkSurfaceCapabilitiesHdrSmpteSt209450GOOGLE(_Wrapped, _t.VkSurfaceCapabilitiesHdrSmpteSt209450GOOGLE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayNativeHdrSurfaceCapabilitiesAMD(_Wrapped, _t.VkDisplayNativeHdrSurfaceCapabilitiesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainDisplayNativeHdrCreateInfoAMD(_Wrapped, _t.VkSwapchainDisplayNativeHdrCreateInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkRefreshCycleDurationGOOGLE = _t.VkRefreshCycleDurationGOOGLE
VkPastPresentationTimingGOOGLE = _t.VkPastPresentationTimingGOOGLE
class VkPresentTimesInfoGOOGLE(_Wrapped, _t.VkPresentTimesInfoGOOGLE):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTimes': ('arr', 'swapchainCount', _t.VkPresentTimeGOOGLE),
    }

VkPresentTimeGOOGLE = _t.VkPresentTimeGOOGLE
class VkIOSSurfaceCreateInfoMVK(_Wrapped, _t.VkIOSSurfaceCreateInfoMVK):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMacOSSurfaceCreateInfoMVK(_Wrapped, _t.VkMacOSSurfaceCreateInfoMVK):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMetalSurfaceCreateInfoEXT(_Wrapped, _t.VkMetalSurfaceCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkViewportWScalingNV = _t.VkViewportWScalingNV
class VkPipelineViewportWScalingStateCreateInfoNV(_Wrapped, _t.VkPipelineViewportWScalingStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewportWScalings': ('arr', 'viewportCount', _t.VkViewportWScalingNV),
    }

VkViewportSwizzleNV = _t.VkViewportSwizzleNV
class VkPipelineViewportSwizzleStateCreateInfoNV(_Wrapped, _t.VkPipelineViewportSwizzleStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewportSwizzles': ('arr', 'viewportCount', _t.VkViewportSwizzleNV),
    }

class VkPhysicalDeviceDiscardRectanglePropertiesEXT(_Wrapped, _t.VkPhysicalDeviceDiscardRectanglePropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineDiscardRectangleStateCreateInfoEXT(_Wrapped, _t.VkPipelineDiscardRectangleStateCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDiscardRectangles': ('arr', 'discardRectangleCount', _t.VkRect2D),
    }

class VkPhysicalDeviceMultiviewPerViewAttributesPropertiesNVX(_Wrapped, _t.VkPhysicalDeviceMultiviewPerViewAttributesPropertiesNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkInputAttachmentAspectReference = _t.VkInputAttachmentAspectReference
VkInputAttachmentAspectReferenceKHR = _t.VkInputAttachmentAspectReferenceKHR
class VkRenderPassInputAttachmentAspectCreateInfo(_Wrapped, _t.VkRenderPassInputAttachmentAspectCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAspectReferences': ('arr', 'aspectReferenceCount', _t.VkInputAttachmentAspectReference),
    }

VkRenderPassInputAttachmentAspectCreateInfoKHR = _t.VkRenderPassInputAttachmentAspectCreateInfoKHR
class VkPhysicalDeviceSurfaceInfo2KHR(_Wrapped, _t.VkPhysicalDeviceSurfaceInfo2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceCapabilities2KHR(_Wrapped, _t.VkSurfaceCapabilities2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceFormat2KHR(_Wrapped, _t.VkSurfaceFormat2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayProperties2KHR(_Wrapped, _t.VkDisplayProperties2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayPlaneProperties2KHR(_Wrapped, _t.VkDisplayPlaneProperties2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayModeProperties2KHR(_Wrapped, _t.VkDisplayModeProperties2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayModeStereoPropertiesNV(_Wrapped, _t.VkDisplayModeStereoPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayPlaneInfo2KHR(_Wrapped, _t.VkDisplayPlaneInfo2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDisplayPlaneCapabilities2KHR(_Wrapped, _t.VkDisplayPlaneCapabilities2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSharedPresentSurfaceCapabilitiesKHR(_Wrapped, _t.VkSharedPresentSurfaceCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainFlagsSurfaceCapabilitiesEXT(_Wrapped, _t.VkSwapchainFlagsSurfaceCapabilitiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSharedPresentSurfaceCapabilities2KHR(_Wrapped, _t.VkSharedPresentSurfaceCapabilities2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevice16BitStorageFeatures(_Wrapped, _t.VkPhysicalDevice16BitStorageFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevice16BitStorageFeaturesKHR = _t.VkPhysicalDevice16BitStorageFeaturesKHR
class VkPhysicalDeviceSubgroupProperties(_Wrapped, _t.VkPhysicalDeviceSubgroupProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderSubgroupExtendedTypesFeatures(_Wrapped, _t.VkPhysicalDeviceShaderSubgroupExtendedTypesFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderSubgroupExtendedTypesFeaturesKHR = _t.VkPhysicalDeviceShaderSubgroupExtendedTypesFeaturesKHR
class VkBufferMemoryRequirementsInfo2(_Wrapped, _t.VkBufferMemoryRequirementsInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferMemoryRequirementsInfo2KHR = _t.VkBufferMemoryRequirementsInfo2KHR
class VkDeviceBufferMemoryRequirements(_Wrapped, _t.VkDeviceBufferMemoryRequirements):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCreateInfo': ('ref', None, _t.VkBufferCreateInfo),
    }

VkDeviceBufferMemoryRequirementsKHR = _t.VkDeviceBufferMemoryRequirementsKHR
class VkImageMemoryRequirementsInfo2(_Wrapped, _t.VkImageMemoryRequirementsInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageMemoryRequirementsInfo2KHR = _t.VkImageMemoryRequirementsInfo2KHR
class VkImageSparseMemoryRequirementsInfo2(_Wrapped, _t.VkImageSparseMemoryRequirementsInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageSparseMemoryRequirementsInfo2KHR = _t.VkImageSparseMemoryRequirementsInfo2KHR
class VkDeviceImageMemoryRequirements(_Wrapped, _t.VkDeviceImageMemoryRequirements):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCreateInfo': ('ref', None, _t.VkImageCreateInfo),
    }

VkDeviceImageMemoryRequirementsKHR = _t.VkDeviceImageMemoryRequirementsKHR
class VkMemoryRequirements2(_Wrapped, _t.VkMemoryRequirements2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryRequirements2KHR = _t.VkMemoryRequirements2KHR
class VkSparseImageMemoryRequirements2(_Wrapped, _t.VkSparseImageMemoryRequirements2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSparseImageMemoryRequirements2KHR = _t.VkSparseImageMemoryRequirements2KHR
class VkPhysicalDevicePointClippingProperties(_Wrapped, _t.VkPhysicalDevicePointClippingProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePointClippingPropertiesKHR = _t.VkPhysicalDevicePointClippingPropertiesKHR
class VkMemoryDedicatedRequirements(_Wrapped, _t.VkMemoryDedicatedRequirements):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryDedicatedRequirementsKHR = _t.VkMemoryDedicatedRequirementsKHR
class VkMemoryDedicatedAllocateInfo(_Wrapped, _t.VkMemoryDedicatedAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryDedicatedAllocateInfoKHR = _t.VkMemoryDedicatedAllocateInfoKHR
class VkImageViewUsageCreateInfo(_Wrapped, _t.VkImageViewUsageCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageViewUsage2CreateInfoKHR(_Wrapped, _t.VkImageViewUsage2CreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageViewSlicedCreateInfoEXT(_Wrapped, _t.VkImageViewSlicedCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageViewUsageCreateInfoKHR = _t.VkImageViewUsageCreateInfoKHR
class VkPipelineTessellationDomainOriginStateCreateInfo(_Wrapped, _t.VkPipelineTessellationDomainOriginStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineTessellationDomainOriginStateCreateInfoKHR = _t.VkPipelineTessellationDomainOriginStateCreateInfoKHR
class VkSamplerYcbcrConversionInfo(_Wrapped, _t.VkSamplerYcbcrConversionInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSamplerYcbcrConversionInfoKHR = _t.VkSamplerYcbcrConversionInfoKHR
class VkSamplerYcbcrConversionCreateInfo(_Wrapped, _t.VkSamplerYcbcrConversionCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSamplerYcbcrConversionCreateInfoKHR = _t.VkSamplerYcbcrConversionCreateInfoKHR
class VkBindImagePlaneMemoryInfo(_Wrapped, _t.VkBindImagePlaneMemoryInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBindImagePlaneMemoryInfoKHR = _t.VkBindImagePlaneMemoryInfoKHR
class VkImagePlaneMemoryRequirementsInfo(_Wrapped, _t.VkImagePlaneMemoryRequirementsInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImagePlaneMemoryRequirementsInfoKHR = _t.VkImagePlaneMemoryRequirementsInfoKHR
class VkPhysicalDeviceSamplerYcbcrConversionFeatures(_Wrapped, _t.VkPhysicalDeviceSamplerYcbcrConversionFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSamplerYcbcrConversionFeaturesKHR = _t.VkPhysicalDeviceSamplerYcbcrConversionFeaturesKHR
class VkSamplerYcbcrConversionImageFormatProperties(_Wrapped, _t.VkSamplerYcbcrConversionImageFormatProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSamplerYcbcrConversionImageFormatPropertiesKHR = _t.VkSamplerYcbcrConversionImageFormatPropertiesKHR
class VkTextureLODGatherFormatPropertiesAMD(_Wrapped, _t.VkTextureLODGatherFormatPropertiesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkConditionalRenderingBeginInfoEXT(_Wrapped, _t.VkConditionalRenderingBeginInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkProtectedSubmitInfo(_Wrapped, _t.VkProtectedSubmitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceProtectedMemoryFeatures(_Wrapped, _t.VkPhysicalDeviceProtectedMemoryFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceProtectedMemoryProperties(_Wrapped, _t.VkPhysicalDeviceProtectedMemoryProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceQueueInfo2(_Wrapped, _t.VkDeviceQueueInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineCoverageToColorStateCreateInfoNV(_Wrapped, _t.VkPipelineCoverageToColorStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSamplerFilterMinmaxProperties(_Wrapped, _t.VkPhysicalDeviceSamplerFilterMinmaxProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSamplerFilterMinmaxPropertiesEXT = _t.VkPhysicalDeviceSamplerFilterMinmaxPropertiesEXT
VkSampleLocationEXT = _t.VkSampleLocationEXT
class VkSampleLocationsInfoEXT(_Wrapped, _t.VkSampleLocationsInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSampleLocations': ('arr', 'sampleLocationsCount', _t.VkSampleLocationEXT),
    }

VkAttachmentSampleLocationsEXT = _t.VkAttachmentSampleLocationsEXT
VkSubpassSampleLocationsEXT = _t.VkSubpassSampleLocationsEXT
class VkRenderPassSampleLocationsBeginInfoEXT(_Wrapped, _t.VkRenderPassSampleLocationsBeginInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachmentInitialSampleLocations': ('arr', 'attachmentInitialSampleLocationsCount', _t.VkAttachmentSampleLocationsEXT),
        'pPostSubpassSampleLocations': ('arr', 'postSubpassSampleLocationsCount', _t.VkSubpassSampleLocationsEXT),
    }

class VkPipelineSampleLocationsStateCreateInfoEXT(_Wrapped, _t.VkPipelineSampleLocationsStateCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSampleLocationsPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceSampleLocationsPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMultisamplePropertiesEXT(_Wrapped, _t.VkMultisamplePropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSamplerReductionModeCreateInfo(_Wrapped, _t.VkSamplerReductionModeCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSamplerReductionModeCreateInfoEXT = _t.VkSamplerReductionModeCreateInfoEXT
class VkPhysicalDeviceBlendOperationAdvancedFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceBlendOperationAdvancedFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultiDrawFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMultiDrawFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceBlendOperationAdvancedPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceBlendOperationAdvancedPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineColorBlendAdvancedStateCreateInfoEXT(_Wrapped, _t.VkPipelineColorBlendAdvancedStateCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceInlineUniformBlockFeatures(_Wrapped, _t.VkPhysicalDeviceInlineUniformBlockFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceInlineUniformBlockFeaturesEXT = _t.VkPhysicalDeviceInlineUniformBlockFeaturesEXT
class VkPhysicalDeviceInlineUniformBlockProperties(_Wrapped, _t.VkPhysicalDeviceInlineUniformBlockProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceInlineUniformBlockPropertiesEXT = _t.VkPhysicalDeviceInlineUniformBlockPropertiesEXT
class VkWriteDescriptorSetInlineUniformBlock(_Wrapped, _t.VkWriteDescriptorSetInlineUniformBlock):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pData': ('bytes', 'dataSize', None),
    }

VkWriteDescriptorSetInlineUniformBlockEXT = _t.VkWriteDescriptorSetInlineUniformBlockEXT
class VkDescriptorPoolInlineUniformBlockCreateInfo(_Wrapped, _t.VkDescriptorPoolInlineUniformBlockCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDescriptorPoolInlineUniformBlockCreateInfoEXT = _t.VkDescriptorPoolInlineUniformBlockCreateInfoEXT
class VkPipelineCoverageModulationStateCreateInfoNV(_Wrapped, _t.VkPipelineCoverageModulationStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCoverageModulationTable': ('arr', 'coverageModulationTableCount', c_float),
    }

class VkImageFormatListCreateInfo(_Wrapped, _t.VkImageFormatListCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewFormats': ('arr', 'viewFormatCount', c_int32),
    }

VkImageFormatListCreateInfoKHR = _t.VkImageFormatListCreateInfoKHR
class VkValidationCacheCreateInfoEXT(_Wrapped, _t.VkValidationCacheCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pInitialData': ('bytes', 'initialDataSize', None),
    }

class VkShaderModuleValidationCacheCreateInfoEXT(_Wrapped, _t.VkShaderModuleValidationCacheCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance3Properties(_Wrapped, _t.VkPhysicalDeviceMaintenance3Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance3PropertiesKHR = _t.VkPhysicalDeviceMaintenance3PropertiesKHR
class VkPhysicalDeviceMaintenance4Features(_Wrapped, _t.VkPhysicalDeviceMaintenance4Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance4FeaturesKHR = _t.VkPhysicalDeviceMaintenance4FeaturesKHR
class VkPhysicalDeviceMaintenance4Properties(_Wrapped, _t.VkPhysicalDeviceMaintenance4Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance4PropertiesKHR = _t.VkPhysicalDeviceMaintenance4PropertiesKHR
class VkPhysicalDeviceMaintenance5Features(_Wrapped, _t.VkPhysicalDeviceMaintenance5Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance5FeaturesKHR = _t.VkPhysicalDeviceMaintenance5FeaturesKHR
class VkPhysicalDeviceMaintenance5Properties(_Wrapped, _t.VkPhysicalDeviceMaintenance5Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance5PropertiesKHR = _t.VkPhysicalDeviceMaintenance5PropertiesKHR
class VkPhysicalDeviceMaintenance6Features(_Wrapped, _t.VkPhysicalDeviceMaintenance6Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance6FeaturesKHR = _t.VkPhysicalDeviceMaintenance6FeaturesKHR
class VkPhysicalDeviceMaintenance6Properties(_Wrapped, _t.VkPhysicalDeviceMaintenance6Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMaintenance6PropertiesKHR = _t.VkPhysicalDeviceMaintenance6PropertiesKHR
class VkPhysicalDeviceMaintenance7FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance7FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance7PropertiesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance7PropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceLayeredApiPropertiesListKHR(_Wrapped, _t.VkPhysicalDeviceLayeredApiPropertiesListKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pLayeredApis': ('arr', 'layeredApiCount', _t.VkPhysicalDeviceLayeredApiPropertiesKHR),
    }

class VkPhysicalDeviceLayeredApiPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceLayeredApiPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceLayeredApiVulkanPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceLayeredApiVulkanPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance8FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance8FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance9FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance9FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance9PropertiesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance9PropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance11FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance11FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance10PropertiesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance10PropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance10FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance10FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance12PropertiesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance12PropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMaintenance12FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceMaintenance12FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueueFamilyOwnershipTransferPropertiesKHR(_Wrapped, _t.VkQueueFamilyOwnershipTransferPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueueFamilyOptimalImageTransferGranularityPropertiesKHR(_Wrapped, _t.VkQueueFamilyOptimalImageTransferGranularityPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderingAreaInfo(_Wrapped, _t.VkRenderingAreaInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentFormats': ('arr', 'colorAttachmentCount', c_int32),
    }

VkRenderingAreaInfoKHR = _t.VkRenderingAreaInfoKHR
class VkDescriptorSetLayoutSupport(_Wrapped, _t.VkDescriptorSetLayoutSupport):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDescriptorSetLayoutSupportKHR = _t.VkDescriptorSetLayoutSupportKHR
class VkPhysicalDeviceShaderDrawParametersFeatures(_Wrapped, _t.VkPhysicalDeviceShaderDrawParametersFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderDrawParameterFeatures = _t.VkPhysicalDeviceShaderDrawParameterFeatures
class VkPhysicalDeviceShaderFloat16Int8Features(_Wrapped, _t.VkPhysicalDeviceShaderFloat16Int8Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderFloat16Int8FeaturesKHR = _t.VkPhysicalDeviceShaderFloat16Int8FeaturesKHR
VkPhysicalDeviceFloat16Int8FeaturesKHR = _t.VkPhysicalDeviceFloat16Int8FeaturesKHR
class VkPhysicalDeviceFloatControlsProperties(_Wrapped, _t.VkPhysicalDeviceFloatControlsProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceFloatControlsPropertiesKHR = _t.VkPhysicalDeviceFloatControlsPropertiesKHR
class VkPhysicalDeviceHostQueryResetFeatures(_Wrapped, _t.VkPhysicalDeviceHostQueryResetFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceHostQueryResetFeaturesEXT = _t.VkPhysicalDeviceHostQueryResetFeaturesEXT
VkNativeBufferUsage2ANDROID = _t.VkNativeBufferUsage2ANDROID
class VkNativeBufferANDROID(_Wrapped, _t.VkNativeBufferANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainImageCreateInfoANDROID(_Wrapped, _t.VkSwapchainImageCreateInfoANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentationPropertiesANDROID(_Wrapped, _t.VkPhysicalDevicePresentationPropertiesANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkShaderResourceUsageAMD = _t.VkShaderResourceUsageAMD
VkShaderStatisticsInfoAMD = _t.VkShaderStatisticsInfoAMD
class VkPhysicalDeviceElapsedTimerQueryFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceElapsedTimerQueryFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceQueueGlobalPriorityCreateInfo(_Wrapped, _t.VkDeviceQueueGlobalPriorityCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDeviceQueueGlobalPriorityCreateInfoKHR = _t.VkDeviceQueueGlobalPriorityCreateInfoKHR
VkDeviceQueueGlobalPriorityCreateInfoEXT = _t.VkDeviceQueueGlobalPriorityCreateInfoEXT
class VkPhysicalDeviceGlobalPriorityQueryFeatures(_Wrapped, _t.VkPhysicalDeviceGlobalPriorityQueryFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceGlobalPriorityQueryFeaturesKHR = _t.VkPhysicalDeviceGlobalPriorityQueryFeaturesKHR
VkPhysicalDeviceGlobalPriorityQueryFeaturesEXT = _t.VkPhysicalDeviceGlobalPriorityQueryFeaturesEXT
class VkQueueFamilyGlobalPriorityProperties(_Wrapped, _t.VkQueueFamilyGlobalPriorityProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkQueueFamilyGlobalPriorityPropertiesKHR = _t.VkQueueFamilyGlobalPriorityPropertiesKHR
VkQueueFamilyGlobalPriorityPropertiesEXT = _t.VkQueueFamilyGlobalPriorityPropertiesEXT
class VkDebugUtilsObjectNameInfoEXT(_Wrapped, _t.VkDebugUtilsObjectNameInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pObjectName': ('str', None, None),
    }

class VkDebugUtilsObjectTagInfoEXT(_Wrapped, _t.VkDebugUtilsObjectTagInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTag': ('bytes', 'tagSize', None),
    }

class VkDebugUtilsLabelEXT(_Wrapped, _t.VkDebugUtilsLabelEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pLabelName': ('str', None, None),
    }

class VkDebugUtilsMessengerCreateInfoEXT(_Wrapped, _t.VkDebugUtilsMessengerCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pfnUserCallback': ('cb', None, _t.PFN_vkDebugUtilsMessengerCallbackEXT),
    }

class VkDebugUtilsMessengerCallbackDataEXT(_Wrapped, _t.VkDebugUtilsMessengerCallbackDataEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMessageIdName': ('str', None, None),
        'pMessage': ('str', None, None),
        'pQueueLabels': ('arr', 'queueLabelCount', _t.VkDebugUtilsLabelEXT),
        'pCmdBufLabels': ('arr', 'cmdBufLabelCount', _t.VkDebugUtilsLabelEXT),
        'pObjects': ('arr', 'objectCount', _t.VkDebugUtilsObjectNameInfoEXT),
    }

class VkPhysicalDeviceDeviceMemoryReportFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDeviceMemoryReportFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceDeviceMemoryReportCreateInfoEXT(_Wrapped, _t.VkDeviceDeviceMemoryReportCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pfnUserCallback': ('cb', None, _t.PFN_vkDeviceMemoryReportCallbackEXT),
    }

class VkDeviceMemoryReportCallbackDataEXT(_Wrapped, _t.VkDeviceMemoryReportCallbackDataEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMemoryHostPointerInfoEXT(_Wrapped, _t.VkImportMemoryHostPointerInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryHostPointerPropertiesEXT(_Wrapped, _t.VkMemoryHostPointerPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalMemoryHostPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceExternalMemoryHostPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceConservativeRasterizationPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceConservativeRasterizationPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCalibratedTimestampInfoKHR(_Wrapped, _t.VkCalibratedTimestampInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkCalibratedTimestampInfoEXT = _t.VkCalibratedTimestampInfoEXT
class VkPhysicalDeviceShaderCorePropertiesAMD(_Wrapped, _t.VkPhysicalDeviceShaderCorePropertiesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderCoreProperties2AMD(_Wrapped, _t.VkPhysicalDeviceShaderCoreProperties2AMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRasterizationConservativeStateCreateInfoEXT(_Wrapped, _t.VkPipelineRasterizationConservativeStateCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorIndexingFeatures(_Wrapped, _t.VkPhysicalDeviceDescriptorIndexingFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDescriptorIndexingFeaturesEXT = _t.VkPhysicalDeviceDescriptorIndexingFeaturesEXT
class VkPhysicalDeviceDescriptorIndexingProperties(_Wrapped, _t.VkPhysicalDeviceDescriptorIndexingProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDescriptorIndexingPropertiesEXT = _t.VkPhysicalDeviceDescriptorIndexingPropertiesEXT
class VkDescriptorSetLayoutBindingFlagsCreateInfo(_Wrapped, _t.VkDescriptorSetLayoutBindingFlagsCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pBindingFlags': ('arr', 'bindingCount', c_uint32),
    }

VkDescriptorSetLayoutBindingFlagsCreateInfoEXT = _t.VkDescriptorSetLayoutBindingFlagsCreateInfoEXT
class VkDescriptorSetVariableDescriptorCountAllocateInfo(_Wrapped, _t.VkDescriptorSetVariableDescriptorCountAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDescriptorCounts': ('arr', 'descriptorSetCount', c_uint32),
    }

VkDescriptorSetVariableDescriptorCountAllocateInfoEXT = _t.VkDescriptorSetVariableDescriptorCountAllocateInfoEXT
class VkDescriptorSetVariableDescriptorCountLayoutSupport(_Wrapped, _t.VkDescriptorSetVariableDescriptorCountLayoutSupport):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDescriptorSetVariableDescriptorCountLayoutSupportEXT = _t.VkDescriptorSetVariableDescriptorCountLayoutSupportEXT
class VkAttachmentDescription2(_Wrapped, _t.VkAttachmentDescription2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkAttachmentDescription2KHR = _t.VkAttachmentDescription2KHR
class VkAttachmentReference2(_Wrapped, _t.VkAttachmentReference2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkAttachmentReference2KHR = _t.VkAttachmentReference2KHR
class VkSubpassDescription2(_Wrapped, _t.VkSubpassDescription2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pInputAttachments': ('arr', 'inputAttachmentCount', _t.VkAttachmentReference2),
        'pColorAttachments': ('arr', 'colorAttachmentCount', _t.VkAttachmentReference2),
        'pResolveAttachments': ('arr', 'colorAttachmentCount', _t.VkAttachmentReference2),
        'pDepthStencilAttachment': ('ref', None, _t.VkAttachmentReference2),
        'pPreserveAttachments': ('arr', 'preserveAttachmentCount', c_uint32),
    }

VkSubpassDescription2KHR = _t.VkSubpassDescription2KHR
class VkSubpassDependency2(_Wrapped, _t.VkSubpassDependency2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSubpassDependency2KHR = _t.VkSubpassDependency2KHR
class VkRenderPassCreateInfo2(_Wrapped, _t.VkRenderPassCreateInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachments': ('arr', 'attachmentCount', _t.VkAttachmentDescription2),
        'pSubpasses': ('arr', 'subpassCount', _t.VkSubpassDescription2),
        'pDependencies': ('arr', 'dependencyCount', _t.VkSubpassDependency2),
        'pCorrelatedViewMasks': ('arr', 'correlatedViewMaskCount', c_uint32),
    }

VkRenderPassCreateInfo2KHR = _t.VkRenderPassCreateInfo2KHR
class VkSubpassBeginInfo(_Wrapped, _t.VkSubpassBeginInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSubpassBeginInfoKHR = _t.VkSubpassBeginInfoKHR
class VkSubpassEndInfo(_Wrapped, _t.VkSubpassEndInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSubpassEndInfoKHR = _t.VkSubpassEndInfoKHR
class VkPhysicalDeviceTimelineSemaphoreFeatures(_Wrapped, _t.VkPhysicalDeviceTimelineSemaphoreFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceTimelineSemaphoreFeaturesKHR = _t.VkPhysicalDeviceTimelineSemaphoreFeaturesKHR
class VkPhysicalDeviceTimelineSemaphoreProperties(_Wrapped, _t.VkPhysicalDeviceTimelineSemaphoreProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceTimelineSemaphorePropertiesKHR = _t.VkPhysicalDeviceTimelineSemaphorePropertiesKHR
class VkSemaphoreTypeCreateInfo(_Wrapped, _t.VkSemaphoreTypeCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSemaphoreTypeCreateInfoKHR = _t.VkSemaphoreTypeCreateInfoKHR
class VkTimelineSemaphoreSubmitInfo(_Wrapped, _t.VkTimelineSemaphoreSubmitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphoreValues': ('arr', 'waitSemaphoreValueCount', c_uint64),
        'pSignalSemaphoreValues': ('arr', 'signalSemaphoreValueCount', c_uint64),
    }

VkTimelineSemaphoreSubmitInfoKHR = _t.VkTimelineSemaphoreSubmitInfoKHR
class VkSemaphoreWaitInfo(_Wrapped, _t.VkSemaphoreWaitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSemaphores': ('arr', 'semaphoreCount', VkSemaphore),
        'pValues': ('arr', 'semaphoreCount', c_uint64),
    }

VkSemaphoreWaitInfoKHR = _t.VkSemaphoreWaitInfoKHR
class VkSemaphoreSignalInfo(_Wrapped, _t.VkSemaphoreSignalInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSemaphoreSignalInfoKHR = _t.VkSemaphoreSignalInfoKHR
VkVertexInputBindingDivisorDescription = _t.VkVertexInputBindingDivisorDescription
VkVertexInputBindingDivisorDescriptionKHR = _t.VkVertexInputBindingDivisorDescriptionKHR
VkVertexInputBindingDivisorDescriptionEXT = _t.VkVertexInputBindingDivisorDescriptionEXT
class VkPipelineVertexInputDivisorStateCreateInfo(_Wrapped, _t.VkPipelineVertexInputDivisorStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVertexBindingDivisors': ('arr', 'vertexBindingDivisorCount', _t.VkVertexInputBindingDivisorDescription),
    }

VkPipelineVertexInputDivisorStateCreateInfoKHR = _t.VkPipelineVertexInputDivisorStateCreateInfoKHR
VkPipelineVertexInputDivisorStateCreateInfoEXT = _t.VkPipelineVertexInputDivisorStateCreateInfoEXT
class VkPhysicalDeviceVertexAttributeDivisorPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceVertexAttributeDivisorPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVertexAttributeDivisorProperties(_Wrapped, _t.VkPhysicalDeviceVertexAttributeDivisorProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceVertexAttributeDivisorPropertiesKHR = _t.VkPhysicalDeviceVertexAttributeDivisorPropertiesKHR
class VkPhysicalDevicePCIBusInfoPropertiesEXT(_Wrapped, _t.VkPhysicalDevicePCIBusInfoPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportAndroidHardwareBufferInfoANDROID(_Wrapped, _t.VkImportAndroidHardwareBufferInfoANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAndroidHardwareBufferUsageANDROID(_Wrapped, _t.VkAndroidHardwareBufferUsageANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAndroidHardwareBufferPropertiesANDROID(_Wrapped, _t.VkAndroidHardwareBufferPropertiesANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetAndroidHardwareBufferInfoANDROID(_Wrapped, _t.VkMemoryGetAndroidHardwareBufferInfoANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAndroidHardwareBufferFormatPropertiesANDROID(_Wrapped, _t.VkAndroidHardwareBufferFormatPropertiesANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferInheritanceConditionalRenderingInfoEXT(_Wrapped, _t.VkCommandBufferInheritanceConditionalRenderingInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalFormatANDROID(_Wrapped, _t.VkExternalFormatANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevice8BitStorageFeatures(_Wrapped, _t.VkPhysicalDevice8BitStorageFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevice8BitStorageFeaturesKHR = _t.VkPhysicalDevice8BitStorageFeaturesKHR
class VkPhysicalDeviceConditionalRenderingFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceConditionalRenderingFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkanMemoryModelFeatures(_Wrapped, _t.VkPhysicalDeviceVulkanMemoryModelFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceVulkanMemoryModelFeaturesKHR = _t.VkPhysicalDeviceVulkanMemoryModelFeaturesKHR
class VkPhysicalDeviceShaderAtomicInt64Features(_Wrapped, _t.VkPhysicalDeviceShaderAtomicInt64Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderAtomicInt64FeaturesKHR = _t.VkPhysicalDeviceShaderAtomicInt64FeaturesKHR
class VkPhysicalDeviceShaderAtomicFloatFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderAtomicFloatFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderAtomicFloat2FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderAtomicFloat2FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVertexAttributeDivisorFeatures(_Wrapped, _t.VkPhysicalDeviceVertexAttributeDivisorFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceVertexAttributeDivisorFeaturesKHR = _t.VkPhysicalDeviceVertexAttributeDivisorFeaturesKHR
VkPhysicalDeviceVertexAttributeDivisorFeaturesEXT = _t.VkPhysicalDeviceVertexAttributeDivisorFeaturesEXT
class VkQueueFamilyCheckpointPropertiesNV(_Wrapped, _t.VkQueueFamilyCheckpointPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCheckpointDataNV(_Wrapped, _t.VkCheckpointDataNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDepthStencilResolveProperties(_Wrapped, _t.VkPhysicalDeviceDepthStencilResolveProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDepthStencilResolvePropertiesKHR = _t.VkPhysicalDeviceDepthStencilResolvePropertiesKHR
class VkSubpassDescriptionDepthStencilResolve(_Wrapped, _t.VkSubpassDescriptionDepthStencilResolve):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDepthStencilResolveAttachment': ('ref', None, _t.VkAttachmentReference2),
    }

VkSubpassDescriptionDepthStencilResolveKHR = _t.VkSubpassDescriptionDepthStencilResolveKHR
class VkImageViewASTCDecodeModeEXT(_Wrapped, _t.VkImageViewASTCDecodeModeEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceASTCDecodeFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceASTCDecodeFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTransformFeedbackFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceTransformFeedbackFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTransformFeedbackPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceTransformFeedbackPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRasterizationStateStreamCreateInfoEXT(_Wrapped, _t.VkPipelineRasterizationStateStreamCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRepresentativeFragmentTestFeaturesNV(_Wrapped, _t.VkPhysicalDeviceRepresentativeFragmentTestFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRepresentativeFragmentTestStateCreateInfoNV(_Wrapped, _t.VkPipelineRepresentativeFragmentTestStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExclusiveScissorFeaturesNV(_Wrapped, _t.VkPhysicalDeviceExclusiveScissorFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineViewportExclusiveScissorStateCreateInfoNV(_Wrapped, _t.VkPipelineViewportExclusiveScissorStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pExclusiveScissors': ('arr', 'exclusiveScissorCount', _t.VkRect2D),
    }

class VkPhysicalDeviceCornerSampledImageFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCornerSampledImageFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceComputeShaderDerivativesFeaturesNV = _t.VkPhysicalDeviceComputeShaderDerivativesFeaturesNV
class VkPhysicalDeviceComputeShaderDerivativesPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceComputeShaderDerivativesPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceFragmentShaderBarycentricFeaturesNV = _t.VkPhysicalDeviceFragmentShaderBarycentricFeaturesNV
class VkPhysicalDeviceShaderImageFootprintFeaturesNV(_Wrapped, _t.VkPhysicalDeviceShaderImageFootprintFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDedicatedAllocationImageAliasingFeaturesNV(_Wrapped, _t.VkPhysicalDeviceDedicatedAllocationImageAliasingFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCopyMemoryIndirectFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceCopyMemoryIndirectFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCopyMemoryIndirectFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCopyMemoryIndirectFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCopyMemoryIndirectPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceCopyMemoryIndirectPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceCopyMemoryIndirectPropertiesNV = _t.VkPhysicalDeviceCopyMemoryIndirectPropertiesNV
class VkPhysicalDeviceMemoryDecompressionFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMemoryDecompressionFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMemoryDecompressionFeaturesNV = _t.VkPhysicalDeviceMemoryDecompressionFeaturesNV
class VkPhysicalDeviceMemoryDecompressionPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceMemoryDecompressionPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMemoryDecompressionPropertiesNV = _t.VkPhysicalDeviceMemoryDecompressionPropertiesNV
class VkShadingRatePaletteNV(_Wrapped, _t.VkShadingRatePaletteNV):
    _spec_ = {
        'pShadingRatePaletteEntries': ('arr', 'shadingRatePaletteEntryCount', c_int32),
    }

class VkPipelineViewportShadingRateImageStateCreateInfoNV(_Wrapped, _t.VkPipelineViewportShadingRateImageStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pShadingRatePalettes': ('arr', 'viewportCount', _t.VkShadingRatePaletteNV),
    }

class VkPhysicalDeviceShadingRateImageFeaturesNV(_Wrapped, _t.VkPhysicalDeviceShadingRateImageFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShadingRateImagePropertiesNV(_Wrapped, _t.VkPhysicalDeviceShadingRateImagePropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceInvocationMaskFeaturesHUAWEI(_Wrapped, _t.VkPhysicalDeviceInvocationMaskFeaturesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkCoarseSampleLocationNV = _t.VkCoarseSampleLocationNV
class VkCoarseSampleOrderCustomNV(_Wrapped, _t.VkCoarseSampleOrderCustomNV):
    _spec_ = {
        'pSampleLocations': ('arr', 'sampleLocationCount', _t.VkCoarseSampleLocationNV),
    }

class VkPipelineViewportCoarseSampleOrderStateCreateInfoNV(_Wrapped, _t.VkPipelineViewportCoarseSampleOrderStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCustomSampleOrders': ('arr', 'customSampleOrderCount', _t.VkCoarseSampleOrderCustomNV),
    }

class VkPhysicalDeviceMeshShaderFeaturesNV(_Wrapped, _t.VkPhysicalDeviceMeshShaderFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMeshShaderPropertiesNV(_Wrapped, _t.VkPhysicalDeviceMeshShaderPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDrawMeshTasksIndirectCommandNV = _t.VkDrawMeshTasksIndirectCommandNV
class VkPhysicalDeviceMeshShaderFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMeshShaderFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMeshShaderPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceMeshShaderPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDrawMeshTasksIndirectCommandEXT = _t.VkDrawMeshTasksIndirectCommandEXT
class VkRayTracingShaderGroupCreateInfoNV(_Wrapped, _t.VkRayTracingShaderGroupCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRayTracingShaderGroupCreateInfoKHR(_Wrapped, _t.VkRayTracingShaderGroupCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRayTracingPipelineCreateInfoNV(_Wrapped, _t.VkRayTracingPipelineCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStages': ('arr', 'stageCount', _t.VkPipelineShaderStageCreateInfo),
        'pGroups': ('arr', 'groupCount', _t.VkRayTracingShaderGroupCreateInfoNV),
    }

class VkRayTracingPipelineCreateInfoKHR(_Wrapped, _t.VkRayTracingPipelineCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStages': ('arr', 'stageCount', _t.VkPipelineShaderStageCreateInfo),
        'pGroups': ('arr', 'groupCount', _t.VkRayTracingShaderGroupCreateInfoKHR),
        'pLibraryInfo': ('ref', None, _t.VkPipelineLibraryCreateInfoKHR),
        'pLibraryInterface': ('ref', None, _t.VkRayTracingPipelineInterfaceCreateInfoKHR),
        'pDynamicState': ('ref', None, _t.VkPipelineDynamicStateCreateInfo),
    }

class VkGeometryTrianglesNV(_Wrapped, _t.VkGeometryTrianglesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGeometryAABBNV(_Wrapped, _t.VkGeometryAABBNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkGeometryDataNV = _t.VkGeometryDataNV
class VkGeometryNV(_Wrapped, _t.VkGeometryNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureInfoNV(_Wrapped, _t.VkAccelerationStructureInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pGeometries': ('arr', 'geometryCount', _t.VkGeometryNV),
    }

class VkAccelerationStructureCreateInfoNV(_Wrapped, _t.VkAccelerationStructureCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindAccelerationStructureMemoryInfoNV(_Wrapped, _t.VkBindAccelerationStructureMemoryInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDeviceIndices': ('arr', 'deviceIndexCount', c_uint32),
    }

class VkWriteDescriptorSetAccelerationStructureKHR(_Wrapped, _t.VkWriteDescriptorSetAccelerationStructureKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAccelerationStructures': ('arr', 'accelerationStructureCount', VkAccelerationStructureKHR),
    }

class VkWriteDescriptorSetAccelerationStructureNV(_Wrapped, _t.VkWriteDescriptorSetAccelerationStructureNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAccelerationStructures': ('arr', 'accelerationStructureCount', VkAccelerationStructureNV),
    }

class VkAccelerationStructureMemoryRequirementsInfoNV(_Wrapped, _t.VkAccelerationStructureMemoryRequirementsInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceAccelerationStructureFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceAccelerationStructureFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingPipelineFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceRayTracingPipelineFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayQueryFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceRayQueryFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceAccelerationStructurePropertiesKHR(_Wrapped, _t.VkPhysicalDeviceAccelerationStructurePropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingPipelinePropertiesKHR(_Wrapped, _t.VkPhysicalDeviceRayTracingPipelinePropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingPropertiesNV(_Wrapped, _t.VkPhysicalDeviceRayTracingPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkStridedDeviceAddressRegionKHR = _t.VkStridedDeviceAddressRegionKHR
VkTraceRaysIndirectCommandKHR = _t.VkTraceRaysIndirectCommandKHR
VkTraceRaysIndirectCommand2KHR = _t.VkTraceRaysIndirectCommand2KHR
class VkPhysicalDeviceRayTracingMaintenance1FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceRayTracingMaintenance1FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDrmFormatModifierPropertiesListEXT(_Wrapped, _t.VkDrmFormatModifierPropertiesListEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDrmFormatModifierProperties': ('arr', 'drmFormatModifierCount', _t.VkDrmFormatModifierPropertiesEXT),
    }

VkDrmFormatModifierPropertiesEXT = _t.VkDrmFormatModifierPropertiesEXT
class VkPhysicalDeviceImageDrmFormatModifierInfoEXT(_Wrapped, _t.VkPhysicalDeviceImageDrmFormatModifierInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pQueueFamilyIndices': ('arr', 'queueFamilyIndexCount', c_uint32),
    }

class VkImageDrmFormatModifierListCreateInfoEXT(_Wrapped, _t.VkImageDrmFormatModifierListCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDrmFormatModifiers': ('arr', 'drmFormatModifierCount', c_uint64),
    }

class VkImageDrmFormatModifierExplicitCreateInfoEXT(_Wrapped, _t.VkImageDrmFormatModifierExplicitCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPlaneLayouts': ('arr', 'drmFormatModifierPlaneCount', _t.VkSubresourceLayout),
    }

class VkImageDrmFormatModifierPropertiesEXT(_Wrapped, _t.VkImageDrmFormatModifierPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageStencilUsageCreateInfo(_Wrapped, _t.VkImageStencilUsageCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageStencilUsageCreateInfoEXT = _t.VkImageStencilUsageCreateInfoEXT
class VkImageStencilUsage2CreateInfoKHR(_Wrapped, _t.VkImageStencilUsage2CreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceMemoryOverallocationCreateInfoAMD(_Wrapped, _t.VkDeviceMemoryOverallocationCreateInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMapFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMapFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMap2FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMap2FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMapOffsetFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMapOffsetFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceFragmentDensityMapOffsetFeaturesQCOM = _t.VkPhysicalDeviceFragmentDensityMapOffsetFeaturesQCOM
class VkPhysicalDeviceFragmentDensityMapPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMapPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMap2PropertiesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMap2PropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMapOffsetPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMapOffsetPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceFragmentDensityMapOffsetPropertiesQCOM = _t.VkPhysicalDeviceFragmentDensityMapOffsetPropertiesQCOM
class VkRenderPassFragmentDensityMapCreateInfoEXT(_Wrapped, _t.VkRenderPassFragmentDensityMapCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderPassFragmentDensityMapOffsetEndInfoEXT(_Wrapped, _t.VkRenderPassFragmentDensityMapOffsetEndInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pFragmentDensityOffsets': ('arr', 'fragmentDensityOffsetCount', _t.VkOffset2D),
    }

VkSubpassFragmentDensityMapOffsetEndInfoQCOM = _t.VkSubpassFragmentDensityMapOffsetEndInfoQCOM
class VkPhysicalDeviceScalarBlockLayoutFeatures(_Wrapped, _t.VkPhysicalDeviceScalarBlockLayoutFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceScalarBlockLayoutFeaturesEXT = _t.VkPhysicalDeviceScalarBlockLayoutFeaturesEXT
class VkSurfaceProtectedCapabilitiesKHR(_Wrapped, _t.VkSurfaceProtectedCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceUniformBufferStandardLayoutFeatures(_Wrapped, _t.VkPhysicalDeviceUniformBufferStandardLayoutFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceUniformBufferStandardLayoutFeaturesKHR = _t.VkPhysicalDeviceUniformBufferStandardLayoutFeaturesKHR
class VkPhysicalDeviceDepthClipEnableFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDepthClipEnableFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRasterizationDepthClipStateCreateInfoEXT(_Wrapped, _t.VkPipelineRasterizationDepthClipStateCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMemoryBudgetPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceMemoryBudgetPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMemoryPriorityFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMemoryPriorityFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryPriorityAllocateInfoEXT(_Wrapped, _t.VkMemoryPriorityAllocateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePageableDeviceLocalMemoryFeaturesEXT(_Wrapped, _t.VkPhysicalDevicePageableDeviceLocalMemoryFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceBufferDeviceAddressFeatures(_Wrapped, _t.VkPhysicalDeviceBufferDeviceAddressFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceBufferDeviceAddressFeaturesKHR = _t.VkPhysicalDeviceBufferDeviceAddressFeaturesKHR
class VkPhysicalDeviceBufferDeviceAddressFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceBufferDeviceAddressFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceBufferAddressFeaturesEXT = _t.VkPhysicalDeviceBufferAddressFeaturesEXT
class VkBufferDeviceAddressInfo(_Wrapped, _t.VkBufferDeviceAddressInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferDeviceAddressInfoKHR = _t.VkBufferDeviceAddressInfoKHR
VkBufferDeviceAddressInfoEXT = _t.VkBufferDeviceAddressInfoEXT
class VkBufferOpaqueCaptureAddressCreateInfo(_Wrapped, _t.VkBufferOpaqueCaptureAddressCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferOpaqueCaptureAddressCreateInfoKHR = _t.VkBufferOpaqueCaptureAddressCreateInfoKHR
class VkBufferDeviceAddressCreateInfoEXT(_Wrapped, _t.VkBufferDeviceAddressCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageViewImageFormatInfoEXT(_Wrapped, _t.VkPhysicalDeviceImageViewImageFormatInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFilterCubicImageViewImageFormatPropertiesEXT(_Wrapped, _t.VkFilterCubicImageViewImageFormatPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImagelessFramebufferFeatures(_Wrapped, _t.VkPhysicalDeviceImagelessFramebufferFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceImagelessFramebufferFeaturesKHR = _t.VkPhysicalDeviceImagelessFramebufferFeaturesKHR
class VkFramebufferAttachmentsCreateInfo(_Wrapped, _t.VkFramebufferAttachmentsCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachmentImageInfos': ('arr', 'attachmentImageInfoCount', _t.VkFramebufferAttachmentImageInfo),
    }

VkFramebufferAttachmentsCreateInfoKHR = _t.VkFramebufferAttachmentsCreateInfoKHR
class VkFramebufferAttachmentImageInfo(_Wrapped, _t.VkFramebufferAttachmentImageInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewFormats': ('arr', 'viewFormatCount', c_int32),
    }

VkFramebufferAttachmentImageInfoKHR = _t.VkFramebufferAttachmentImageInfoKHR
class VkRenderPassAttachmentBeginInfo(_Wrapped, _t.VkRenderPassAttachmentBeginInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAttachments': ('arr', 'attachmentCount', VkImageView),
    }

VkRenderPassAttachmentBeginInfoKHR = _t.VkRenderPassAttachmentBeginInfoKHR
class VkPhysicalDeviceTextureCompressionASTCHDRFeatures(_Wrapped, _t.VkPhysicalDeviceTextureCompressionASTCHDRFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceTextureCompressionASTCHDRFeaturesEXT = _t.VkPhysicalDeviceTextureCompressionASTCHDRFeaturesEXT
class VkPhysicalDeviceCooperativeMatrixFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixPropertiesNV(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCooperativeMatrixPropertiesNV(_Wrapped, _t.VkCooperativeMatrixPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceYcbcrImageArraysFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceYcbcrImageArraysFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceYcbcrImageMipmapsFeaturesNV(_Wrapped, _t.VkPhysicalDeviceYcbcrImageMipmapsFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkYcbcrImageMipmapsImageFormatPropertiesNV(_Wrapped, _t.VkYcbcrImageMipmapsImageFormatPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageViewHandleInfoNVX(_Wrapped, _t.VkImageViewHandleInfoNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageViewAddressPropertiesNVX(_Wrapped, _t.VkImageViewAddressPropertiesNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPresentFrameTokenGGP(_Wrapped, _t.VkPresentFrameTokenGGP):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineCreationFeedback = _t.VkPipelineCreationFeedback
VkPipelineCreationFeedbackEXT = _t.VkPipelineCreationFeedbackEXT
class VkPipelineCreationFeedbackCreateInfo(_Wrapped, _t.VkPipelineCreationFeedbackCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPipelineCreationFeedback': ('ref', None, _t.VkPipelineCreationFeedback),
        'pPipelineStageCreationFeedbacks': ('arr', 'pipelineStageCreationFeedbackCount', _t.VkPipelineCreationFeedback),
    }

VkPipelineCreationFeedbackCreateInfoEXT = _t.VkPipelineCreationFeedbackCreateInfoEXT
class VkSurfaceFullScreenExclusiveInfoEXT(_Wrapped, _t.VkSurfaceFullScreenExclusiveInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceFullScreenExclusiveWin32InfoEXT(_Wrapped, _t.VkSurfaceFullScreenExclusiveWin32InfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceCapabilitiesFullScreenExclusiveEXT(_Wrapped, _t.VkSurfaceCapabilitiesFullScreenExclusiveEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentBarrierFeaturesNV(_Wrapped, _t.VkPhysicalDevicePresentBarrierFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceCapabilitiesPresentBarrierNV(_Wrapped, _t.VkSurfaceCapabilitiesPresentBarrierNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainPresentBarrierCreateInfoNV(_Wrapped, _t.VkSwapchainPresentBarrierCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePerformanceQueryFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePerformanceQueryFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePerformanceQueryPropertiesKHR(_Wrapped, _t.VkPhysicalDevicePerformanceQueryPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceCounterKHR(_Wrapped, _t.VkPerformanceCounterKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceCounterDescriptionKHR(_Wrapped, _t.VkPerformanceCounterDescriptionKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueryPoolPerformanceCreateInfoKHR(_Wrapped, _t.VkQueryPoolPerformanceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCounterIndices': ('arr', 'counterIndexCount', c_uint32),
    }

VkPerformanceCounterResultKHR = _t.VkPerformanceCounterResultKHR
class VkAcquireProfilingLockInfoKHR(_Wrapped, _t.VkAcquireProfilingLockInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceQuerySubmitInfoKHR(_Wrapped, _t.VkPerformanceQuerySubmitInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceQueryReservationInfoKHR(_Wrapped, _t.VkPerformanceQueryReservationInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkHeadlessSurfaceCreateInfoEXT(_Wrapped, _t.VkHeadlessSurfaceCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCoverageReductionModeFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCoverageReductionModeFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineCoverageReductionStateCreateInfoNV(_Wrapped, _t.VkPipelineCoverageReductionStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFramebufferMixedSamplesCombinationNV(_Wrapped, _t.VkFramebufferMixedSamplesCombinationNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderIntegerFunctions2FeaturesINTEL(_Wrapped, _t.VkPhysicalDeviceShaderIntegerFunctions2FeaturesINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPerformanceValueDataINTEL = _t.VkPerformanceValueDataINTEL
VkPerformanceValueINTEL = _t.VkPerformanceValueINTEL
class VkInitializePerformanceApiInfoINTEL(_Wrapped, _t.VkInitializePerformanceApiInfoINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueryPoolPerformanceQueryCreateInfoINTEL(_Wrapped, _t.VkQueryPoolPerformanceQueryCreateInfoINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkQueryPoolCreateInfoINTEL = _t.VkQueryPoolCreateInfoINTEL
class VkPerformanceMarkerInfoINTEL(_Wrapped, _t.VkPerformanceMarkerInfoINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceStreamMarkerInfoINTEL(_Wrapped, _t.VkPerformanceStreamMarkerInfoINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceOverrideInfoINTEL(_Wrapped, _t.VkPerformanceOverrideInfoINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceConfigurationAcquireInfoINTEL(_Wrapped, _t.VkPerformanceConfigurationAcquireInfoINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderClockFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderClockFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceIndexTypeUint8Features(_Wrapped, _t.VkPhysicalDeviceIndexTypeUint8Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceIndexTypeUint8FeaturesKHR = _t.VkPhysicalDeviceIndexTypeUint8FeaturesKHR
VkPhysicalDeviceIndexTypeUint8FeaturesEXT = _t.VkPhysicalDeviceIndexTypeUint8FeaturesEXT
class VkPhysicalDeviceShaderSMBuiltinsPropertiesNV(_Wrapped, _t.VkPhysicalDeviceShaderSMBuiltinsPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderSMBuiltinsFeaturesNV(_Wrapped, _t.VkPhysicalDeviceShaderSMBuiltinsFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShaderInterlockFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceFragmentShaderInterlockFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSeparateDepthStencilLayoutsFeatures(_Wrapped, _t.VkPhysicalDeviceSeparateDepthStencilLayoutsFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSeparateDepthStencilLayoutsFeaturesKHR = _t.VkPhysicalDeviceSeparateDepthStencilLayoutsFeaturesKHR
class VkAttachmentReferenceStencilLayout(_Wrapped, _t.VkAttachmentReferenceStencilLayout):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePrimitiveTopologyListRestartFeaturesEXT(_Wrapped, _t.VkPhysicalDevicePrimitiveTopologyListRestartFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkAttachmentReferenceStencilLayoutKHR = _t.VkAttachmentReferenceStencilLayoutKHR
class VkAttachmentDescriptionStencilLayout(_Wrapped, _t.VkAttachmentDescriptionStencilLayout):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkAttachmentDescriptionStencilLayoutKHR = _t.VkAttachmentDescriptionStencilLayoutKHR
class VkPhysicalDevicePipelineExecutablePropertiesFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePipelineExecutablePropertiesFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineInfoKHR(_Wrapped, _t.VkPipelineInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineInfoEXT = _t.VkPipelineInfoEXT
class VkPipelineExecutablePropertiesKHR(_Wrapped, _t.VkPipelineExecutablePropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineExecutableInfoKHR(_Wrapped, _t.VkPipelineExecutableInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineExecutableStatisticValueKHR = _t.VkPipelineExecutableStatisticValueKHR
class VkPipelineExecutableStatisticKHR(_Wrapped, _t.VkPipelineExecutableStatisticKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineExecutableInternalRepresentationKHR(_Wrapped, _t.VkPipelineExecutableInternalRepresentationKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pData': ('bytes', 'dataSize', None),
    }

class VkPhysicalDeviceShaderDemoteToHelperInvocationFeatures(_Wrapped, _t.VkPhysicalDeviceShaderDemoteToHelperInvocationFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderDemoteToHelperInvocationFeaturesEXT = _t.VkPhysicalDeviceShaderDemoteToHelperInvocationFeaturesEXT
class VkPhysicalDeviceTexelBufferAlignmentFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceTexelBufferAlignmentFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTexelBufferAlignmentProperties(_Wrapped, _t.VkPhysicalDeviceTexelBufferAlignmentProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceTexelBufferAlignmentPropertiesEXT = _t.VkPhysicalDeviceTexelBufferAlignmentPropertiesEXT
class VkPhysicalDeviceSubgroupSizeControlFeatures(_Wrapped, _t.VkPhysicalDeviceSubgroupSizeControlFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSubgroupSizeControlFeaturesEXT = _t.VkPhysicalDeviceSubgroupSizeControlFeaturesEXT
class VkPhysicalDeviceSubgroupSizeControlProperties(_Wrapped, _t.VkPhysicalDeviceSubgroupSizeControlProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSubgroupSizeControlPropertiesEXT = _t.VkPhysicalDeviceSubgroupSizeControlPropertiesEXT
class VkPipelineShaderStageRequiredSubgroupSizeCreateInfo(_Wrapped, _t.VkPipelineShaderStageRequiredSubgroupSizeCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineShaderStageRequiredSubgroupSizeCreateInfoEXT = _t.VkPipelineShaderStageRequiredSubgroupSizeCreateInfoEXT
VkShaderRequiredSubgroupSizeCreateInfoEXT = _t.VkShaderRequiredSubgroupSizeCreateInfoEXT
class VkSubpassShadingPipelineCreateInfoHUAWEI(_Wrapped, _t.VkSubpassShadingPipelineCreateInfoHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSubpassShadingPropertiesHUAWEI(_Wrapped, _t.VkPhysicalDeviceSubpassShadingPropertiesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceClusterCullingShaderPropertiesHUAWEI(_Wrapped, _t.VkPhysicalDeviceClusterCullingShaderPropertiesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryOpaqueCaptureAddressAllocateInfo(_Wrapped, _t.VkMemoryOpaqueCaptureAddressAllocateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryOpaqueCaptureAddressAllocateInfoKHR = _t.VkMemoryOpaqueCaptureAddressAllocateInfoKHR
class VkDeviceMemoryOpaqueCaptureAddressInfo(_Wrapped, _t.VkDeviceMemoryOpaqueCaptureAddressInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDeviceMemoryOpaqueCaptureAddressInfoKHR = _t.VkDeviceMemoryOpaqueCaptureAddressInfoKHR
class VkPhysicalDeviceLineRasterizationFeatures(_Wrapped, _t.VkPhysicalDeviceLineRasterizationFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceLineRasterizationFeaturesKHR = _t.VkPhysicalDeviceLineRasterizationFeaturesKHR
VkPhysicalDeviceLineRasterizationFeaturesEXT = _t.VkPhysicalDeviceLineRasterizationFeaturesEXT
class VkPhysicalDeviceLineRasterizationProperties(_Wrapped, _t.VkPhysicalDeviceLineRasterizationProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceLineRasterizationPropertiesKHR = _t.VkPhysicalDeviceLineRasterizationPropertiesKHR
VkPhysicalDeviceLineRasterizationPropertiesEXT = _t.VkPhysicalDeviceLineRasterizationPropertiesEXT
class VkPipelineRasterizationLineStateCreateInfo(_Wrapped, _t.VkPipelineRasterizationLineStateCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineRasterizationLineStateCreateInfoKHR = _t.VkPipelineRasterizationLineStateCreateInfoKHR
VkPipelineRasterizationLineStateCreateInfoEXT = _t.VkPipelineRasterizationLineStateCreateInfoEXT
class VkPhysicalDevicePipelineCreationCacheControlFeatures(_Wrapped, _t.VkPhysicalDevicePipelineCreationCacheControlFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePipelineCreationCacheControlFeaturesEXT = _t.VkPhysicalDevicePipelineCreationCacheControlFeaturesEXT
class VkPhysicalDeviceVulkan11Features(_Wrapped, _t.VkPhysicalDeviceVulkan11Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan11Properties(_Wrapped, _t.VkPhysicalDeviceVulkan11Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan12Features(_Wrapped, _t.VkPhysicalDeviceVulkan12Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan12Properties(_Wrapped, _t.VkPhysicalDeviceVulkan12Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan13Features(_Wrapped, _t.VkPhysicalDeviceVulkan13Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan13Properties(_Wrapped, _t.VkPhysicalDeviceVulkan13Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan14Features(_Wrapped, _t.VkPhysicalDeviceVulkan14Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkan14Properties(_Wrapped, _t.VkPhysicalDeviceVulkan14Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCopySrcLayouts': ('arr', 'copySrcLayoutCount', c_int32),
        'pCopyDstLayouts': ('arr', 'copyDstLayoutCount', c_int32),
    }

class VkPipelineCompilerControlCreateInfoAMD(_Wrapped, _t.VkPipelineCompilerControlCreateInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCoherentMemoryFeaturesAMD(_Wrapped, _t.VkPhysicalDeviceCoherentMemoryFeaturesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkGpaPerfBlockPropertiesAMD = _t.VkGpaPerfBlockPropertiesAMD
class VkPhysicalDeviceGpaFeaturesAMD(_Wrapped, _t.VkPhysicalDeviceGpaFeaturesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceGpaPropertiesAMD(_Wrapped, _t.VkPhysicalDeviceGpaPropertiesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPerfBlocks': ('arr', 'perfBlockCount', _t.VkGpaPerfBlockPropertiesAMD),
    }

class VkPhysicalDeviceGpaProperties2AMD(_Wrapped, _t.VkPhysicalDeviceGpaProperties2AMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkGpaPerfCounterAMD = _t.VkGpaPerfCounterAMD
class VkGpaSampleBeginInfoAMD(_Wrapped, _t.VkGpaSampleBeginInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPerfCounters': ('arr', 'perfCounterCount', _t.VkGpaPerfCounterAMD),
    }

class VkGpaDeviceClockModeInfoAMD(_Wrapped, _t.VkGpaDeviceClockModeInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGpaDeviceGetClockInfoAMD(_Wrapped, _t.VkGpaDeviceGetClockInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGpaSessionCreateInfoAMD(_Wrapped, _t.VkGpaSessionCreateInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFaultData(_Wrapped, _t.VkFaultData):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFaultCallbackInfo(_Wrapped, _t.VkFaultCallbackInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pFaults': ('arr', 'faultCount', _t.VkFaultData),
        'pfnFaultCallback': ('cb', None, _t.PFN_vkFaultCallbackFunction),
    }

class VkPhysicalDeviceToolProperties(_Wrapped, _t.VkPhysicalDeviceToolProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceToolPropertiesEXT = _t.VkPhysicalDeviceToolPropertiesEXT
class VkSamplerCustomBorderColorCreateInfoEXT(_Wrapped, _t.VkSamplerCustomBorderColorCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCustomBorderColorPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceCustomBorderColorPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCustomBorderColorFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceCustomBorderColorFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSamplerBorderColorComponentMappingCreateInfoEXT(_Wrapped, _t.VkSamplerBorderColorComponentMappingCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceBorderColorSwizzleFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceBorderColorSwizzleFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDeviceOrHostAddressKHR = _t.VkDeviceOrHostAddressKHR
VkDeviceOrHostAddressConstKHR = _t.VkDeviceOrHostAddressConstKHR
VkDeviceOrHostAddressConstAMDX = _t.VkDeviceOrHostAddressConstAMDX
class VkAccelerationStructureGeometryTrianglesDataKHR(_Wrapped, _t.VkAccelerationStructureGeometryTrianglesDataKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureGeometryAabbsDataKHR(_Wrapped, _t.VkAccelerationStructureGeometryAabbsDataKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureGeometryInstancesDataKHR(_Wrapped, _t.VkAccelerationStructureGeometryInstancesDataKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureGeometryLinearSweptSpheresDataNV(_Wrapped, _t.VkAccelerationStructureGeometryLinearSweptSpheresDataNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureGeometrySpheresDataNV(_Wrapped, _t.VkAccelerationStructureGeometrySpheresDataNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkAccelerationStructureGeometryDataKHR = _t.VkAccelerationStructureGeometryDataKHR
class VkAccelerationStructureGeometryKHR(_Wrapped, _t.VkAccelerationStructureGeometryKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureBuildGeometryInfoKHR(_Wrapped, _t.VkAccelerationStructureBuildGeometryInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pGeometries': ('arr', 'geometryCount', _t.VkAccelerationStructureGeometryKHR),
        'ppGeometries': ('ptrs', 'geometryCount', _t.VkAccelerationStructureGeometryKHR),
    }

VkAccelerationStructureBuildRangeInfoKHR = _t.VkAccelerationStructureBuildRangeInfoKHR
class VkAccelerationStructureCreateInfoKHR(_Wrapped, _t.VkAccelerationStructureCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkAabbPositionsKHR = _t.VkAabbPositionsKHR
VkAabbPositionsNV = _t.VkAabbPositionsNV
VkTransformMatrixKHR = _t.VkTransformMatrixKHR
VkTransformMatrixNV = _t.VkTransformMatrixNV
VkAccelerationStructureInstanceKHR = _t.VkAccelerationStructureInstanceKHR
VkAccelerationStructureInstanceNV = _t.VkAccelerationStructureInstanceNV
class VkAccelerationStructureDeviceAddressInfoKHR(_Wrapped, _t.VkAccelerationStructureDeviceAddressInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureVersionInfoKHR(_Wrapped, _t.VkAccelerationStructureVersionInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVersionData': ('arr', None, c_uint8),
    }

class VkCopyAccelerationStructureInfoKHR(_Wrapped, _t.VkCopyAccelerationStructureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyAccelerationStructureToMemoryInfoKHR(_Wrapped, _t.VkCopyAccelerationStructureToMemoryInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyMemoryToAccelerationStructureInfoKHR(_Wrapped, _t.VkCopyMemoryToAccelerationStructureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRayTracingPipelineInterfaceCreateInfoKHR(_Wrapped, _t.VkRayTracingPipelineInterfaceCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineLibraryCreateInfoKHR(_Wrapped, _t.VkPipelineLibraryCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pLibraries': ('arr', 'libraryCount', VkPipeline),
    }

VkRefreshObjectKHR = _t.VkRefreshObjectKHR
class VkRefreshObjectListKHR(_Wrapped, _t.VkRefreshObjectListKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pObjects': ('arr', 'objectCount', _t.VkRefreshObjectKHR),
    }

class VkPhysicalDeviceExtendedDynamicStateFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceExtendedDynamicStateFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExtendedDynamicState2FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceExtendedDynamicState2FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExtendedDynamicState3FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceExtendedDynamicState3FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExtendedDynamicState3PropertiesEXT(_Wrapped, _t.VkPhysicalDeviceExtendedDynamicState3PropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExtendedFlagsFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceExtendedFlagsFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkColorBlendEquationEXT = _t.VkColorBlendEquationEXT
VkColorBlendAdvancedEXT = _t.VkColorBlendAdvancedEXT
class VkRenderPassTransformBeginInfoQCOM(_Wrapped, _t.VkRenderPassTransformBeginInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyCommandTransformInfoQCOM(_Wrapped, _t.VkCopyCommandTransformInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferInheritanceRenderPassTransformInfoQCOM(_Wrapped, _t.VkCommandBufferInheritanceRenderPassTransformInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePartitionedAccelerationStructureFeaturesNV(_Wrapped, _t.VkPhysicalDevicePartitionedAccelerationStructureFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePartitionedAccelerationStructurePropertiesNV(_Wrapped, _t.VkPhysicalDevicePartitionedAccelerationStructurePropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBuildPartitionedAccelerationStructureIndirectCommandNV = _t.VkBuildPartitionedAccelerationStructureIndirectCommandNV
class VkPartitionedAccelerationStructureFlagsNV(_Wrapped, _t.VkPartitionedAccelerationStructureFlagsNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPartitionedAccelerationStructureWriteInstanceDataNV = _t.VkPartitionedAccelerationStructureWriteInstanceDataNV
VkPartitionedAccelerationStructureUpdateInstanceDataNV = _t.VkPartitionedAccelerationStructureUpdateInstanceDataNV
VkPartitionedAccelerationStructureWritePartitionTranslationDataNV = _t.VkPartitionedAccelerationStructureWritePartitionTranslationDataNV
class VkWriteDescriptorSetPartitionedAccelerationStructureNV(_Wrapped, _t.VkWriteDescriptorSetPartitionedAccelerationStructureNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAccelerationStructures': ('arr', 'accelerationStructureCount', c_uint64),
    }

class VkPartitionedAccelerationStructureInstancesInputNV(_Wrapped, _t.VkPartitionedAccelerationStructureInstancesInputNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBuildPartitionedAccelerationStructureInfoNV(_Wrapped, _t.VkBuildPartitionedAccelerationStructureInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDiagnosticsConfigFeaturesNV(_Wrapped, _t.VkPhysicalDeviceDiagnosticsConfigFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceDiagnosticsConfigCreateInfoNV(_Wrapped, _t.VkDeviceDiagnosticsConfigCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineOfflineCreateInfo(_Wrapped, _t.VkPipelineOfflineCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeatures(_Wrapped, _t.VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeaturesKHR = _t.VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeaturesKHR
class VkPhysicalDeviceShaderSubgroupUniformControlFlowFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderSubgroupUniformControlFlowFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRobustness2FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceRobustness2FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceRobustness2FeaturesEXT = _t.VkPhysicalDeviceRobustness2FeaturesEXT
class VkPhysicalDeviceRobustness2PropertiesKHR(_Wrapped, _t.VkPhysicalDeviceRobustness2PropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceRobustness2PropertiesEXT = _t.VkPhysicalDeviceRobustness2PropertiesEXT
class VkPhysicalDeviceImageRobustnessFeatures(_Wrapped, _t.VkPhysicalDeviceImageRobustnessFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceImageRobustnessFeaturesEXT = _t.VkPhysicalDeviceImageRobustnessFeaturesEXT
class VkPhysicalDeviceWorkgroupMemoryExplicitLayoutFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceWorkgroupMemoryExplicitLayoutFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevice4444FormatsFeaturesEXT(_Wrapped, _t.VkPhysicalDevice4444FormatsFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSubpassShadingFeaturesHUAWEI(_Wrapped, _t.VkPhysicalDeviceSubpassShadingFeaturesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceClusterCullingShaderFeaturesHUAWEI(_Wrapped, _t.VkPhysicalDeviceClusterCullingShaderFeaturesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceClusterCullingShaderVrsFeaturesHUAWEI(_Wrapped, _t.VkPhysicalDeviceClusterCullingShaderVrsFeaturesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferCopy2(_Wrapped, _t.VkBufferCopy2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferCopy2KHR = _t.VkBufferCopy2KHR
class VkImageCopy2(_Wrapped, _t.VkImageCopy2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageCopy2KHR = _t.VkImageCopy2KHR
class VkImageBlit2(_Wrapped, _t.VkImageBlit2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageBlit2KHR = _t.VkImageBlit2KHR
class VkBufferImageCopy2(_Wrapped, _t.VkBufferImageCopy2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferImageCopy2KHR = _t.VkBufferImageCopy2KHR
class VkImageResolve2(_Wrapped, _t.VkImageResolve2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageResolve2KHR = _t.VkImageResolve2KHR
class VkCopyBufferInfo2(_Wrapped, _t.VkCopyBufferInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkBufferCopy2),
    }

VkCopyBufferInfo2KHR = _t.VkCopyBufferInfo2KHR
class VkCopyImageInfo2(_Wrapped, _t.VkCopyImageInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkImageCopy2),
    }

VkCopyImageInfo2KHR = _t.VkCopyImageInfo2KHR
class VkBlitImageInfo2(_Wrapped, _t.VkBlitImageInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkImageBlit2),
    }

VkBlitImageInfo2KHR = _t.VkBlitImageInfo2KHR
class VkCopyBufferToImageInfo2(_Wrapped, _t.VkCopyBufferToImageInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkBufferImageCopy2),
    }

VkCopyBufferToImageInfo2KHR = _t.VkCopyBufferToImageInfo2KHR
class VkCopyImageToBufferInfo2(_Wrapped, _t.VkCopyImageToBufferInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkBufferImageCopy2),
    }

VkCopyImageToBufferInfo2KHR = _t.VkCopyImageToBufferInfo2KHR
class VkResolveImageInfo2(_Wrapped, _t.VkResolveImageInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkImageResolve2),
    }

VkResolveImageInfo2KHR = _t.VkResolveImageInfo2KHR
class VkPhysicalDeviceShaderImageAtomicInt64FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderImageAtomicInt64FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFragmentShadingRateAttachmentInfoKHR(_Wrapped, _t.VkFragmentShadingRateAttachmentInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pFragmentShadingRateAttachment': ('ref', None, _t.VkAttachmentReference2),
    }

class VkPipelineFragmentShadingRateStateCreateInfoKHR(_Wrapped, _t.VkPipelineFragmentShadingRateStateCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShadingRateFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceFragmentShadingRateFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShadingRatePropertiesKHR(_Wrapped, _t.VkPhysicalDeviceFragmentShadingRatePropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShadingRateKHR(_Wrapped, _t.VkPhysicalDeviceFragmentShadingRateKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderTerminateInvocationFeatures(_Wrapped, _t.VkPhysicalDeviceShaderTerminateInvocationFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderTerminateInvocationFeaturesKHR = _t.VkPhysicalDeviceShaderTerminateInvocationFeaturesKHR
class VkPhysicalDeviceFragmentShadingRateEnumsFeaturesNV(_Wrapped, _t.VkPhysicalDeviceFragmentShadingRateEnumsFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShadingRateEnumsPropertiesNV(_Wrapped, _t.VkPhysicalDeviceFragmentShadingRateEnumsPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineFragmentShadingRateEnumStateCreateInfoNV(_Wrapped, _t.VkPipelineFragmentShadingRateEnumStateCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureBuildSizesInfoKHR(_Wrapped, _t.VkAccelerationStructureBuildSizesInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImage2DViewOf3DFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceImage2DViewOf3DFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageSlicedViewOf3DFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceImageSlicedViewOf3DFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceAttachmentFeedbackLoopDynamicStateFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceAttachmentFeedbackLoopDynamicStateFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceLegacyVertexAttributesFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceLegacyVertexAttributesFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceLegacyVertexAttributesPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceLegacyVertexAttributesPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMutableDescriptorTypeFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMutableDescriptorTypeFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceMutableDescriptorTypeFeaturesVALVE = _t.VkPhysicalDeviceMutableDescriptorTypeFeaturesVALVE
class VkMutableDescriptorTypeListEXT(_Wrapped, _t.VkMutableDescriptorTypeListEXT):
    _spec_ = {
        'pDescriptorTypes': ('arr', 'descriptorTypeCount', c_int32),
    }

VkMutableDescriptorTypeListVALVE = _t.VkMutableDescriptorTypeListVALVE
class VkMutableDescriptorTypeCreateInfoEXT(_Wrapped, _t.VkMutableDescriptorTypeCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMutableDescriptorTypeLists': ('arr', 'mutableDescriptorTypeListCount', _t.VkMutableDescriptorTypeListEXT),
    }

VkMutableDescriptorTypeCreateInfoVALVE = _t.VkMutableDescriptorTypeCreateInfoVALVE
class VkPhysicalDeviceDepthClipControlFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDepthClipControlFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceZeroInitializeDeviceMemoryFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceZeroInitializeDeviceMemoryFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBeginCustomResolveInfoEXT(_Wrapped, _t.VkBeginCustomResolveInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCustomResolveFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceCustomResolveFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCustomResolveCreateInfoEXT(_Wrapped, _t.VkCustomResolveCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentFormats': ('arr', 'colorAttachmentCount', c_int32),
    }

class VkPhysicalDeviceDeviceGeneratedCommandsFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDeviceGeneratedCommandsFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDeviceGeneratedCommandsPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceDeviceGeneratedCommandsPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGeneratedCommandsPipelineInfoEXT(_Wrapped, _t.VkGeneratedCommandsPipelineInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGeneratedCommandsShaderInfoEXT(_Wrapped, _t.VkGeneratedCommandsShaderInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pShaders': ('arr', 'shaderCount', VkShaderEXT),
    }

class VkGeneratedCommandsMemoryRequirementsInfoEXT(_Wrapped, _t.VkGeneratedCommandsMemoryRequirementsInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkIndirectExecutionSetPipelineInfoEXT(_Wrapped, _t.VkIndirectExecutionSetPipelineInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkIndirectExecutionSetShaderLayoutInfoEXT(_Wrapped, _t.VkIndirectExecutionSetShaderLayoutInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSetLayouts': ('arr', 'setLayoutCount', VkDescriptorSetLayout),
    }

class VkIndirectExecutionSetShaderInfoEXT(_Wrapped, _t.VkIndirectExecutionSetShaderInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pInitialShaders': ('arr', 'shaderCount', VkShaderEXT),
        'pSetLayoutInfos': ('arr', 'shaderCount', _t.VkIndirectExecutionSetShaderLayoutInfoEXT),
        'pPushConstantRanges': ('arr', 'pushConstantRangeCount', _t.VkPushConstantRange),
    }

VkIndirectExecutionSetInfoEXT = _t.VkIndirectExecutionSetInfoEXT
class VkIndirectExecutionSetCreateInfoEXT(_Wrapped, _t.VkIndirectExecutionSetCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGeneratedCommandsInfoEXT(_Wrapped, _t.VkGeneratedCommandsInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkWriteIndirectExecutionSetPipelineEXT(_Wrapped, _t.VkWriteIndirectExecutionSetPipelineEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkWriteIndirectExecutionSetShaderEXT(_Wrapped, _t.VkWriteIndirectExecutionSetShaderEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkIndirectCommandsLayoutCreateInfoEXT(_Wrapped, _t.VkIndirectCommandsLayoutCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTokens': ('arr', 'tokenCount', _t.VkIndirectCommandsLayoutTokenEXT),
    }

class VkIndirectCommandsLayoutTokenEXT(_Wrapped, _t.VkIndirectCommandsLayoutTokenEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDrawIndirectCountIndirectCommandEXT = _t.VkDrawIndirectCountIndirectCommandEXT
VkIndirectCommandsVertexBufferTokenEXT = _t.VkIndirectCommandsVertexBufferTokenEXT
VkBindVertexBufferIndirectCommandEXT = _t.VkBindVertexBufferIndirectCommandEXT
VkIndirectCommandsIndexBufferTokenEXT = _t.VkIndirectCommandsIndexBufferTokenEXT
VkBindIndexBufferIndirectCommandEXT = _t.VkBindIndexBufferIndirectCommandEXT
VkIndirectCommandsPushConstantTokenEXT = _t.VkIndirectCommandsPushConstantTokenEXT
VkIndirectCommandsExecutionSetTokenEXT = _t.VkIndirectCommandsExecutionSetTokenEXT
VkIndirectCommandsTokenDataEXT = _t.VkIndirectCommandsTokenDataEXT
class VkPipelineViewportDepthClipControlCreateInfoEXT(_Wrapped, _t.VkPipelineViewportDepthClipControlCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDepthClampControlFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDepthClampControlFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineViewportDepthClampControlCreateInfoEXT(_Wrapped, _t.VkPipelineViewportDepthClampControlCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDepthClampRange': ('ref', None, _t.VkDepthClampRangeEXT),
    }

class VkPhysicalDeviceVertexInputDynamicStateFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceVertexInputDynamicStateFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalMemoryRDMAFeaturesNV(_Wrapped, _t.VkPhysicalDeviceExternalMemoryRDMAFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderRelaxedExtendedInstructionFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderRelaxedExtendedInstructionFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVertexInputBindingDescription2EXT(_Wrapped, _t.VkVertexInputBindingDescription2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVertexInputAttributeDescription2EXT(_Wrapped, _t.VkVertexInputAttributeDescription2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceColorWriteEnableFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceColorWriteEnableFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineColorWriteCreateInfoEXT(_Wrapped, _t.VkPipelineColorWriteCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorWriteEnables': ('arr', 'attachmentCount', c_uint32),
    }

class VkMemoryBarrier2(_Wrapped, _t.VkMemoryBarrier2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryBarrier2KHR = _t.VkMemoryBarrier2KHR
class VkImageMemoryBarrier2(_Wrapped, _t.VkImageMemoryBarrier2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageMemoryBarrier2KHR = _t.VkImageMemoryBarrier2KHR
class VkBufferMemoryBarrier2(_Wrapped, _t.VkBufferMemoryBarrier2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBufferMemoryBarrier2KHR = _t.VkBufferMemoryBarrier2KHR
class VkMemoryBarrierAccessFlags3KHR(_Wrapped, _t.VkMemoryBarrierAccessFlags3KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDependencyInfo(_Wrapped, _t.VkDependencyInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMemoryBarriers': ('arr', 'memoryBarrierCount', _t.VkMemoryBarrier2),
        'pBufferMemoryBarriers': ('arr', 'bufferMemoryBarrierCount', _t.VkBufferMemoryBarrier2),
        'pImageMemoryBarriers': ('arr', 'imageMemoryBarrierCount', _t.VkImageMemoryBarrier2),
    }

VkDependencyInfoKHR = _t.VkDependencyInfoKHR
class VkSemaphoreSubmitInfo(_Wrapped, _t.VkSemaphoreSubmitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSemaphoreSubmitInfoKHR = _t.VkSemaphoreSubmitInfoKHR
class VkCommandBufferSubmitInfo(_Wrapped, _t.VkCommandBufferSubmitInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkCommandBufferSubmitInfoKHR = _t.VkCommandBufferSubmitInfoKHR
class VkSubmitInfo2(_Wrapped, _t.VkSubmitInfo2):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pWaitSemaphoreInfos': ('arr', 'waitSemaphoreInfoCount', _t.VkSemaphoreSubmitInfo),
        'pCommandBufferInfos': ('arr', 'commandBufferInfoCount', _t.VkCommandBufferSubmitInfo),
        'pSignalSemaphoreInfos': ('arr', 'signalSemaphoreInfoCount', _t.VkSemaphoreSubmitInfo),
    }

VkSubmitInfo2KHR = _t.VkSubmitInfo2KHR
class VkQueueFamilyCheckpointProperties2NV(_Wrapped, _t.VkQueueFamilyCheckpointProperties2NV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCheckpointData2NV(_Wrapped, _t.VkCheckpointData2NV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSynchronization2Features(_Wrapped, _t.VkPhysicalDeviceSynchronization2Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSynchronization2FeaturesKHR = _t.VkPhysicalDeviceSynchronization2FeaturesKHR
class VkPhysicalDeviceUnifiedImageLayoutsFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceUnifiedImageLayoutsFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceHostImageCopyFeatures(_Wrapped, _t.VkPhysicalDeviceHostImageCopyFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceHostImageCopyFeaturesEXT = _t.VkPhysicalDeviceHostImageCopyFeaturesEXT
class VkPhysicalDeviceHostImageCopyProperties(_Wrapped, _t.VkPhysicalDeviceHostImageCopyProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCopySrcLayouts': ('arr', 'copySrcLayoutCount', c_int32),
        'pCopyDstLayouts': ('arr', 'copyDstLayoutCount', c_int32),
    }

VkPhysicalDeviceHostImageCopyPropertiesEXT = _t.VkPhysicalDeviceHostImageCopyPropertiesEXT
class VkMemoryToImageCopy(_Wrapped, _t.VkMemoryToImageCopy):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryToImageCopyEXT = _t.VkMemoryToImageCopyEXT
class VkImageToMemoryCopy(_Wrapped, _t.VkImageToMemoryCopy):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageToMemoryCopyEXT = _t.VkImageToMemoryCopyEXT
class VkCopyMemoryToImageInfo(_Wrapped, _t.VkCopyMemoryToImageInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkMemoryToImageCopy),
    }

VkCopyMemoryToImageInfoEXT = _t.VkCopyMemoryToImageInfoEXT
class VkCopyImageToMemoryInfo(_Wrapped, _t.VkCopyImageToMemoryInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkImageToMemoryCopy),
    }

VkCopyImageToMemoryInfoEXT = _t.VkCopyImageToMemoryInfoEXT
class VkCopyImageToImageInfo(_Wrapped, _t.VkCopyImageToImageInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkImageCopy2),
    }

VkCopyImageToImageInfoEXT = _t.VkCopyImageToImageInfoEXT
class VkHostImageLayoutTransitionInfo(_Wrapped, _t.VkHostImageLayoutTransitionInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkHostImageLayoutTransitionInfoEXT = _t.VkHostImageLayoutTransitionInfoEXT
class VkSubresourceHostMemcpySize(_Wrapped, _t.VkSubresourceHostMemcpySize):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSubresourceHostMemcpySizeEXT = _t.VkSubresourceHostMemcpySizeEXT
class VkHostImageCopyDevicePerformanceQuery(_Wrapped, _t.VkHostImageCopyDevicePerformanceQuery):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkHostImageCopyDevicePerformanceQueryEXT = _t.VkHostImageCopyDevicePerformanceQueryEXT
class VkPhysicalDeviceVulkanSC10Properties(_Wrapped, _t.VkPhysicalDeviceVulkanSC10Properties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelinePoolSize(_Wrapped, _t.VkPipelinePoolSize):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceObjectReservationCreateInfo(_Wrapped, _t.VkDeviceObjectReservationCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPipelineCacheCreateInfos': ('arr', 'pipelineCacheCreateInfoCount', _t.VkPipelineCacheCreateInfo),
        'pPipelinePoolSizes': ('arr', 'pipelinePoolSizeCount', _t.VkPipelinePoolSize),
    }

class VkCommandPoolMemoryReservationCreateInfo(_Wrapped, _t.VkCommandPoolMemoryReservationCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandPoolMemoryConsumption(_Wrapped, _t.VkCommandPoolMemoryConsumption):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVulkanSC10Features(_Wrapped, _t.VkPhysicalDeviceVulkanSC10Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePrimitivesGeneratedQueryFeaturesEXT(_Wrapped, _t.VkPhysicalDevicePrimitivesGeneratedQueryFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceLegacyDitheringFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceLegacyDitheringFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultisampledRenderToSingleSampledFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMultisampledRenderToSingleSampledFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceCapabilitiesPresentId2KHR(_Wrapped, _t.VkSurfaceCapabilitiesPresentId2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceCapabilitiesPresentWait2KHR(_Wrapped, _t.VkSurfaceCapabilitiesPresentWait2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSubpassResolvePerformanceQueryEXT(_Wrapped, _t.VkSubpassResolvePerformanceQueryEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMultisampledRenderToSingleSampledInfoEXT(_Wrapped, _t.VkMultisampledRenderToSingleSampledInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultisampledRenderToSwapchainFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMultisampledRenderToSwapchainFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePipelineProtectedAccessFeatures(_Wrapped, _t.VkPhysicalDevicePipelineProtectedAccessFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePipelineProtectedAccessFeaturesEXT = _t.VkPhysicalDevicePipelineProtectedAccessFeaturesEXT
class VkQueueFamilyVideoPropertiesKHR(_Wrapped, _t.VkQueueFamilyVideoPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueueFamilyQueryResultStatusPropertiesKHR(_Wrapped, _t.VkQueueFamilyQueryResultStatusPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoProfileListInfoKHR(_Wrapped, _t.VkVideoProfileListInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pProfiles': ('arr', 'profileCount', _t.VkVideoProfileInfoKHR),
    }

class VkPhysicalDeviceVideoFormatInfoKHR(_Wrapped, _t.VkPhysicalDeviceVideoFormatInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoFormatPropertiesKHR(_Wrapped, _t.VkVideoFormatPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeQuantizationMapCapabilitiesKHR(_Wrapped, _t.VkVideoEncodeQuantizationMapCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264QuantizationMapCapabilitiesKHR(_Wrapped, _t.VkVideoEncodeH264QuantizationMapCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265QuantizationMapCapabilitiesKHR(_Wrapped, _t.VkVideoEncodeH265QuantizationMapCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1QuantizationMapCapabilitiesKHR(_Wrapped, _t.VkVideoEncodeAV1QuantizationMapCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoFormatQuantizationMapPropertiesKHR(_Wrapped, _t.VkVideoFormatQuantizationMapPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoFormatH265QuantizationMapPropertiesKHR(_Wrapped, _t.VkVideoFormatH265QuantizationMapPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoFormatAV1QuantizationMapPropertiesKHR(_Wrapped, _t.VkVideoFormatAV1QuantizationMapPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoProfileInfoKHR(_Wrapped, _t.VkVideoProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoCapabilitiesKHR(_Wrapped, _t.VkVideoCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoSessionMemoryRequirementsKHR(_Wrapped, _t.VkVideoSessionMemoryRequirementsKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindVideoSessionMemoryInfoKHR(_Wrapped, _t.VkBindVideoSessionMemoryInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoPictureResourceInfoKHR(_Wrapped, _t.VkVideoPictureResourceInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoReferenceSlotInfoKHR(_Wrapped, _t.VkVideoReferenceSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPictureResource': ('ref', None, _t.VkVideoPictureResourceInfoKHR),
    }

class VkVideoDecodeCapabilitiesKHR(_Wrapped, _t.VkVideoDecodeCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeUsageInfoKHR(_Wrapped, _t.VkVideoDecodeUsageInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeInfoKHR(_Wrapped, _t.VkVideoDecodeInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSetupReferenceSlot': ('ref', None, _t.VkVideoReferenceSlotInfoKHR),
        'pReferenceSlots': ('arr', 'referenceSlotCount', _t.VkVideoReferenceSlotInfoKHR),
    }

class VkPhysicalDeviceVideoMaintenance1FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoMaintenance1FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoMaintenance2FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoMaintenance2FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoInlineQueryInfoKHR(_Wrapped, _t.VkVideoInlineQueryInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH264ProfileInfoKHR(_Wrapped, _t.VkVideoDecodeH264ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH264CapabilitiesKHR(_Wrapped, _t.VkVideoDecodeH264CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH264SessionParametersAddInfoKHR(_Wrapped, _t.VkVideoDecodeH264SessionParametersAddInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH264SessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoDecodeH264SessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pParametersAddInfo': ('ref', None, _t.VkVideoDecodeH264SessionParametersAddInfoKHR),
    }

class VkVideoDecodeH264InlineSessionParametersInfoKHR(_Wrapped, _t.VkVideoDecodeH264InlineSessionParametersInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH264PictureInfoKHR(_Wrapped, _t.VkVideoDecodeH264PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSliceOffsets': ('arr', 'sliceCount', c_uint32),
    }

class VkVideoDecodeH264DpbSlotInfoKHR(_Wrapped, _t.VkVideoDecodeH264DpbSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH265ProfileInfoKHR(_Wrapped, _t.VkVideoDecodeH265ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH265CapabilitiesKHR(_Wrapped, _t.VkVideoDecodeH265CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH265SessionParametersAddInfoKHR(_Wrapped, _t.VkVideoDecodeH265SessionParametersAddInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH265SessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoDecodeH265SessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pParametersAddInfo': ('ref', None, _t.VkVideoDecodeH265SessionParametersAddInfoKHR),
    }

class VkVideoDecodeH265InlineSessionParametersInfoKHR(_Wrapped, _t.VkVideoDecodeH265InlineSessionParametersInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeH265PictureInfoKHR(_Wrapped, _t.VkVideoDecodeH265PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSliceSegmentOffsets': ('arr', 'sliceSegmentCount', c_uint32),
    }

class VkVideoDecodeH265DpbSlotInfoKHR(_Wrapped, _t.VkVideoDecodeH265DpbSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoDecodeVP9FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoDecodeVP9FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeVP9ProfileInfoKHR(_Wrapped, _t.VkVideoDecodeVP9ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeVP9CapabilitiesKHR(_Wrapped, _t.VkVideoDecodeVP9CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeVP9PictureInfoKHR(_Wrapped, _t.VkVideoDecodeVP9PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeAV1ProfileInfoKHR(_Wrapped, _t.VkVideoDecodeAV1ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeAV1CapabilitiesKHR(_Wrapped, _t.VkVideoDecodeAV1CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeAV1SessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoDecodeAV1SessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeAV1InlineSessionParametersInfoKHR(_Wrapped, _t.VkVideoDecodeAV1InlineSessionParametersInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoDecodeAV1PictureInfoKHR(_Wrapped, _t.VkVideoDecodeAV1PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTileOffsets': ('arr', 'tileCount', c_uint32),
        'pTileSizes': ('arr', 'tileCount', c_uint32),
    }

class VkVideoDecodeAV1DpbSlotInfoKHR(_Wrapped, _t.VkVideoDecodeAV1DpbSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoSessionCreateInfoKHR(_Wrapped, _t.VkVideoSessionCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVideoProfile': ('ref', None, _t.VkVideoProfileInfoKHR),
        'pStdHeaderVersion': ('ref', None, _t.VkExtensionProperties),
    }

class VkVideoSessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoSessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoSessionParametersUpdateInfoKHR(_Wrapped, _t.VkVideoSessionParametersUpdateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeSessionParametersGetInfoKHR(_Wrapped, _t.VkVideoEncodeSessionParametersGetInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeSessionParametersFeedbackInfoKHR(_Wrapped, _t.VkVideoEncodeSessionParametersFeedbackInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoBeginCodingInfoKHR(_Wrapped, _t.VkVideoBeginCodingInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pReferenceSlots': ('arr', 'referenceSlotCount', _t.VkVideoReferenceSlotInfoKHR),
    }

class VkVideoEndCodingInfoKHR(_Wrapped, _t.VkVideoEndCodingInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoCodingControlInfoKHR(_Wrapped, _t.VkVideoCodingControlInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeUsageInfoKHR(_Wrapped, _t.VkVideoEncodeUsageInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeInfoKHR(_Wrapped, _t.VkVideoEncodeInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSetupReferenceSlot': ('ref', None, _t.VkVideoReferenceSlotInfoKHR),
        'pReferenceSlots': ('arr', 'referenceSlotCount', _t.VkVideoReferenceSlotInfoKHR),
    }

class VkVideoEncodeQuantizationMapInfoKHR(_Wrapped, _t.VkVideoEncodeQuantizationMapInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeQuantizationMapSessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoEncodeQuantizationMapSessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoEncodeQuantizationMapFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoEncodeQuantizationMapFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueryPoolVideoEncodeFeedbackCreateInfoKHR(_Wrapped, _t.VkQueryPoolVideoEncodeFeedbackCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeQualityLevelInfoKHR(_Wrapped, _t.VkVideoEncodeQualityLevelInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoEncodeQualityLevelInfoKHR(_Wrapped, _t.VkPhysicalDeviceVideoEncodeQualityLevelInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVideoProfile': ('ref', None, _t.VkVideoProfileInfoKHR),
    }

class VkVideoEncodeQualityLevelPropertiesKHR(_Wrapped, _t.VkVideoEncodeQualityLevelPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeRateControlInfoKHR(_Wrapped, _t.VkVideoEncodeRateControlInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pLayers': ('arr', 'layerCount', _t.VkVideoEncodeRateControlLayerInfoKHR),
    }

class VkVideoEncodeRateControlLayerInfoKHR(_Wrapped, _t.VkVideoEncodeRateControlLayerInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeCapabilitiesKHR(_Wrapped, _t.VkVideoEncodeCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoEncodeFeedback2FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoEncodeFeedback2FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeFeedback2CapabilitiesKHR(_Wrapped, _t.VkVideoEncodeFeedback2CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueryPoolVideoEncodePerPartitionFeedbackCreateInfoKHR(_Wrapped, _t.VkQueryPoolVideoEncodePerPartitionFeedbackCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264CapabilitiesKHR(_Wrapped, _t.VkVideoEncodeH264CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264QualityLevelPropertiesKHR(_Wrapped, _t.VkVideoEncodeH264QualityLevelPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264SessionCreateInfoKHR(_Wrapped, _t.VkVideoEncodeH264SessionCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264SessionParametersAddInfoKHR(_Wrapped, _t.VkVideoEncodeH264SessionParametersAddInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264SessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoEncodeH264SessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pParametersAddInfo': ('ref', None, _t.VkVideoEncodeH264SessionParametersAddInfoKHR),
    }

class VkVideoEncodeH264SessionParametersGetInfoKHR(_Wrapped, _t.VkVideoEncodeH264SessionParametersGetInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264SessionParametersFeedbackInfoKHR(_Wrapped, _t.VkVideoEncodeH264SessionParametersFeedbackInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264DpbSlotInfoKHR(_Wrapped, _t.VkVideoEncodeH264DpbSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264PictureInfoKHR(_Wrapped, _t.VkVideoEncodeH264PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pNaluSliceEntries': ('arr', 'naluSliceEntryCount', _t.VkVideoEncodeH264NaluSliceInfoKHR),
    }

class VkVideoEncodeH264ProfileInfoKHR(_Wrapped, _t.VkVideoEncodeH264ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264NaluSliceInfoKHR(_Wrapped, _t.VkVideoEncodeH264NaluSliceInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264RateControlInfoKHR(_Wrapped, _t.VkVideoEncodeH264RateControlInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkVideoEncodeH264QpKHR = _t.VkVideoEncodeH264QpKHR
VkVideoEncodeH264FrameSizeKHR = _t.VkVideoEncodeH264FrameSizeKHR
class VkVideoEncodeH264GopRemainingFrameInfoKHR(_Wrapped, _t.VkVideoEncodeH264GopRemainingFrameInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH264RateControlLayerInfoKHR(_Wrapped, _t.VkVideoEncodeH264RateControlLayerInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265CapabilitiesKHR(_Wrapped, _t.VkVideoEncodeH265CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265QualityLevelPropertiesKHR(_Wrapped, _t.VkVideoEncodeH265QualityLevelPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265SessionCreateInfoKHR(_Wrapped, _t.VkVideoEncodeH265SessionCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265SessionParametersAddInfoKHR(_Wrapped, _t.VkVideoEncodeH265SessionParametersAddInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265SessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoEncodeH265SessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pParametersAddInfo': ('ref', None, _t.VkVideoEncodeH265SessionParametersAddInfoKHR),
    }

class VkVideoEncodeH265SessionParametersGetInfoKHR(_Wrapped, _t.VkVideoEncodeH265SessionParametersGetInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265SessionParametersFeedbackInfoKHR(_Wrapped, _t.VkVideoEncodeH265SessionParametersFeedbackInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265PictureInfoKHR(_Wrapped, _t.VkVideoEncodeH265PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pNaluSliceSegmentEntries': ('arr', 'naluSliceSegmentEntryCount', _t.VkVideoEncodeH265NaluSliceSegmentInfoKHR),
    }

class VkVideoEncodeH265NaluSliceSegmentInfoKHR(_Wrapped, _t.VkVideoEncodeH265NaluSliceSegmentInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265RateControlInfoKHR(_Wrapped, _t.VkVideoEncodeH265RateControlInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkVideoEncodeH265QpKHR = _t.VkVideoEncodeH265QpKHR
VkVideoEncodeH265FrameSizeKHR = _t.VkVideoEncodeH265FrameSizeKHR
class VkVideoEncodeH265GopRemainingFrameInfoKHR(_Wrapped, _t.VkVideoEncodeH265GopRemainingFrameInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265RateControlLayerInfoKHR(_Wrapped, _t.VkVideoEncodeH265RateControlLayerInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265ProfileInfoKHR(_Wrapped, _t.VkVideoEncodeH265ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeH265DpbSlotInfoKHR(_Wrapped, _t.VkVideoEncodeH265DpbSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1CapabilitiesKHR(_Wrapped, _t.VkVideoEncodeAV1CapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1QualityLevelPropertiesKHR(_Wrapped, _t.VkVideoEncodeAV1QualityLevelPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoEncodeAV1FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoEncodeAV1FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1SessionCreateInfoKHR(_Wrapped, _t.VkVideoEncodeAV1SessionCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1SessionParametersCreateInfoKHR(_Wrapped, _t.VkVideoEncodeAV1SessionParametersCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1DpbSlotInfoKHR(_Wrapped, _t.VkVideoEncodeAV1DpbSlotInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1PictureInfoKHR(_Wrapped, _t.VkVideoEncodeAV1PictureInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1ProfileInfoKHR(_Wrapped, _t.VkVideoEncodeAV1ProfileInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1RateControlInfoKHR(_Wrapped, _t.VkVideoEncodeAV1RateControlInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkVideoEncodeAV1QIndexKHR = _t.VkVideoEncodeAV1QIndexKHR
VkVideoEncodeAV1FrameSizeKHR = _t.VkVideoEncodeAV1FrameSizeKHR
class VkVideoEncodeAV1GopRemainingFrameInfoKHR(_Wrapped, _t.VkVideoEncodeAV1GopRemainingFrameInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeAV1RateControlLayerInfoKHR(_Wrapped, _t.VkVideoEncodeAV1RateControlLayerInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceInheritedViewportScissorFeaturesNV(_Wrapped, _t.VkPhysicalDeviceInheritedViewportScissorFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferInheritanceViewportScissorInfoNV(_Wrapped, _t.VkCommandBufferInheritanceViewportScissorInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pViewportDepths': ('ref', None, _t.VkViewport),
    }

class VkPhysicalDeviceYcbcr2Plane444FormatsFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceYcbcr2Plane444FormatsFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceProvokingVertexFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceProvokingVertexFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceProvokingVertexPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceProvokingVertexPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRasterizationProvokingVertexStateCreateInfoEXT(_Wrapped, _t.VkPipelineRasterizationProvokingVertexStateCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeIntraRefreshCapabilitiesKHR(_Wrapped, _t.VkVideoEncodeIntraRefreshCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeSessionIntraRefreshCreateInfoKHR(_Wrapped, _t.VkVideoEncodeSessionIntraRefreshCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeIntraRefreshInfoKHR(_Wrapped, _t.VkVideoEncodeIntraRefreshInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoReferenceIntraRefreshInfoKHR(_Wrapped, _t.VkVideoReferenceIntraRefreshInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoEncodeIntraRefreshFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceVideoEncodeIntraRefreshFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCuModuleCreateInfoNVX(_Wrapped, _t.VkCuModuleCreateInfoNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pData': ('bytes', 'dataSize', None),
    }

class VkCuModuleTexturingModeCreateInfoNVX(_Wrapped, _t.VkCuModuleTexturingModeCreateInfoNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCuFunctionCreateInfoNVX(_Wrapped, _t.VkCuFunctionCreateInfoNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pName': ('str', None, None),
    }

class VkCuLaunchInfoNVX(_Wrapped, _t.VkCuLaunchInfoNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorBufferFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDescriptorBufferFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorBufferPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceDescriptorBufferPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorBufferDensityMapPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceDescriptorBufferDensityMapPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorAddressInfoEXT(_Wrapped, _t.VkDescriptorAddressInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorBufferBindingInfoEXT(_Wrapped, _t.VkDescriptorBufferBindingInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorBufferBindingPushDescriptorBufferHandleEXT(_Wrapped, _t.VkDescriptorBufferBindingPushDescriptorBufferHandleEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDescriptorDataEXT = _t.VkDescriptorDataEXT
class VkDescriptorGetInfoEXT(_Wrapped, _t.VkDescriptorGetInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferCaptureDescriptorDataInfoEXT(_Wrapped, _t.VkBufferCaptureDescriptorDataInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageCaptureDescriptorDataInfoEXT(_Wrapped, _t.VkImageCaptureDescriptorDataInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageViewCaptureDescriptorDataInfoEXT(_Wrapped, _t.VkImageViewCaptureDescriptorDataInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSamplerCaptureDescriptorDataInfoEXT(_Wrapped, _t.VkSamplerCaptureDescriptorDataInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureCaptureDescriptorDataInfoEXT(_Wrapped, _t.VkAccelerationStructureCaptureDescriptorDataInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpaqueCaptureDescriptorDataCreateInfoEXT(_Wrapped, _t.VkOpaqueCaptureDescriptorDataCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderIntegerDotProductFeatures(_Wrapped, _t.VkPhysicalDeviceShaderIntegerDotProductFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderIntegerDotProductFeaturesKHR = _t.VkPhysicalDeviceShaderIntegerDotProductFeaturesKHR
class VkPhysicalDeviceShaderIntegerDotProductProperties(_Wrapped, _t.VkPhysicalDeviceShaderIntegerDotProductProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderIntegerDotProductPropertiesKHR = _t.VkPhysicalDeviceShaderIntegerDotProductPropertiesKHR
class VkPhysicalDeviceDrmPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceDrmPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShaderBarycentricFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceFragmentShaderBarycentricFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentShaderBarycentricPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceFragmentShaderBarycentricPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderFmaFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderFmaFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingMotionBlurFeaturesNV(_Wrapped, _t.VkPhysicalDeviceRayTracingMotionBlurFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingValidationFeaturesNV(_Wrapped, _t.VkPhysicalDeviceRayTracingValidationFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingLinearSweptSpheresFeaturesNV(_Wrapped, _t.VkPhysicalDeviceRayTracingLinearSweptSpheresFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureGeometryMotionTrianglesDataNV(_Wrapped, _t.VkAccelerationStructureGeometryMotionTrianglesDataNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureMotionInfoNV(_Wrapped, _t.VkAccelerationStructureMotionInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSRTDataNV = _t.VkSRTDataNV
VkAccelerationStructureSRTMotionInstanceNV = _t.VkAccelerationStructureSRTMotionInstanceNV
VkAccelerationStructureMatrixMotionInstanceNV = _t.VkAccelerationStructureMatrixMotionInstanceNV
VkAccelerationStructureMotionInstanceDataNV = _t.VkAccelerationStructureMotionInstanceDataNV
VkAccelerationStructureMotionInstanceNV = _t.VkAccelerationStructureMotionInstanceNV
class VkMemoryGetRemoteAddressInfoNV(_Wrapped, _t.VkMemoryGetRemoteAddressInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMemoryBufferCollectionFUCHSIA(_Wrapped, _t.VkImportMemoryBufferCollectionFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferCollectionImageCreateInfoFUCHSIA(_Wrapped, _t.VkBufferCollectionImageCreateInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferCollectionBufferCreateInfoFUCHSIA(_Wrapped, _t.VkBufferCollectionBufferCreateInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferCollectionCreateInfoFUCHSIA(_Wrapped, _t.VkBufferCollectionCreateInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferCollectionPropertiesFUCHSIA(_Wrapped, _t.VkBufferCollectionPropertiesFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferConstraintsInfoFUCHSIA(_Wrapped, _t.VkBufferConstraintsInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSysmemColorSpaceFUCHSIA(_Wrapped, _t.VkSysmemColorSpaceFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageFormatConstraintsInfoFUCHSIA(_Wrapped, _t.VkImageFormatConstraintsInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorSpaces': ('arr', 'colorSpaceCount', _t.VkSysmemColorSpaceFUCHSIA),
    }

class VkImageConstraintsInfoFUCHSIA(_Wrapped, _t.VkImageConstraintsInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pFormatConstraints': ('arr', 'formatConstraintsCount', _t.VkImageFormatConstraintsInfoFUCHSIA),
    }

class VkBufferCollectionConstraintsInfoFUCHSIA(_Wrapped, _t.VkBufferCollectionConstraintsInfoFUCHSIA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCudaModuleCreateInfoNV(_Wrapped, _t.VkCudaModuleCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pData': ('bytes', 'dataSize', None),
    }

class VkCudaFunctionCreateInfoNV(_Wrapped, _t.VkCudaFunctionCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pName': ('str', None, None),
    }

class VkCudaLaunchInfoNV(_Wrapped, _t.VkCudaLaunchInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRGBA10X6FormatsFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceRGBA10X6FormatsFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFormatProperties3(_Wrapped, _t.VkFormatProperties3):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkFormatProperties3KHR = _t.VkFormatProperties3KHR
class VkFormatProperties4KHR(_Wrapped, _t.VkFormatProperties4KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDrmFormatModifierPropertiesList2EXT(_Wrapped, _t.VkDrmFormatModifierPropertiesList2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDrmFormatModifierProperties': ('arr', 'drmFormatModifierCount', _t.VkDrmFormatModifierProperties2EXT),
    }

VkDrmFormatModifierProperties2EXT = _t.VkDrmFormatModifierProperties2EXT
class VkAndroidHardwareBufferFormatProperties2ANDROID(_Wrapped, _t.VkAndroidHardwareBufferFormatProperties2ANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineRenderingCreateInfo(_Wrapped, _t.VkPipelineRenderingCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentFormats': ('arr', 'colorAttachmentCount', c_int32),
    }

VkPipelineRenderingCreateInfoKHR = _t.VkPipelineRenderingCreateInfoKHR
class VkRenderingInfo(_Wrapped, _t.VkRenderingInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachments': ('arr', 'colorAttachmentCount', _t.VkRenderingAttachmentInfo),
        'pDepthAttachment': ('ref', None, _t.VkRenderingAttachmentInfo),
        'pStencilAttachment': ('ref', None, _t.VkRenderingAttachmentInfo),
    }

VkRenderingInfoKHR = _t.VkRenderingInfoKHR
class VkRenderingEndInfoKHR(_Wrapped, _t.VkRenderingEndInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkRenderingEndInfoEXT = _t.VkRenderingEndInfoEXT
class VkRenderingAttachmentInfo(_Wrapped, _t.VkRenderingAttachmentInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkRenderingAttachmentInfoKHR = _t.VkRenderingAttachmentInfoKHR
class VkRenderingFragmentShadingRateAttachmentInfoKHR(_Wrapped, _t.VkRenderingFragmentShadingRateAttachmentInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderingFragmentDensityMapAttachmentInfoEXT(_Wrapped, _t.VkRenderingFragmentDensityMapAttachmentInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDynamicRenderingFeatures(_Wrapped, _t.VkPhysicalDeviceDynamicRenderingFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDynamicRenderingFeaturesKHR = _t.VkPhysicalDeviceDynamicRenderingFeaturesKHR
class VkCommandBufferInheritanceRenderingInfo(_Wrapped, _t.VkCommandBufferInheritanceRenderingInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentFormats': ('arr', 'colorAttachmentCount', c_int32),
    }

VkCommandBufferInheritanceRenderingInfoKHR = _t.VkCommandBufferInheritanceRenderingInfoKHR
class VkAttachmentSampleCountInfoAMD(_Wrapped, _t.VkAttachmentSampleCountInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentSamples': ('arr', 'colorAttachmentCount', c_int32),
    }

VkAttachmentSampleCountInfoNV = _t.VkAttachmentSampleCountInfoNV
class VkMultiviewPerViewAttributesInfoNVX(_Wrapped, _t.VkMultiviewPerViewAttributesInfoNVX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageViewMinLodFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceImageViewMinLodFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageViewMinLodCreateInfoEXT(_Wrapped, _t.VkImageViewMinLodCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesARM = _t.VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesARM
class VkPhysicalDeviceLinearColorAttachmentFeaturesNV(_Wrapped, _t.VkPhysicalDeviceLinearColorAttachmentFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceGraphicsPipelineLibraryFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceGraphicsPipelineLibraryFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePipelineBinaryFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePipelineBinaryFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDevicePipelineBinaryInternalCacheControlKHR(_Wrapped, _t.VkDevicePipelineBinaryInternalCacheControlKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePipelineBinaryPropertiesKHR(_Wrapped, _t.VkPhysicalDevicePipelineBinaryPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceGraphicsPipelineLibraryPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceGraphicsPipelineLibraryPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGraphicsPipelineLibraryCreateInfoEXT(_Wrapped, _t.VkGraphicsPipelineLibraryCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDataGraphNeuralAcceleratorStatisticsFeaturesARM(_Wrapped, _t.VkPhysicalDeviceDataGraphNeuralAcceleratorStatisticsFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineNeuralStatisticsCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineNeuralStatisticsCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineSessionNeuralStatisticsCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineSessionNeuralStatisticsCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorExplicitTilingFormatPropertiesARM(_Wrapped, _t.VkTensorExplicitTilingFormatPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorRollingBackingCreateInfoARM(_Wrapped, _t.VkTensorRollingBackingCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorSetHostMappingFeaturesVALVE(_Wrapped, _t.VkPhysicalDeviceDescriptorSetHostMappingFeaturesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorSetBindingReferenceVALVE(_Wrapped, _t.VkDescriptorSetBindingReferenceVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorSetLayoutHostMappingInfoVALVE(_Wrapped, _t.VkDescriptorSetLayoutHostMappingInfoVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceNestedCommandBufferFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceNestedCommandBufferFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceNestedCommandBufferPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceNestedCommandBufferPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderModuleIdentifierFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderModuleIdentifierFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderModuleIdentifierPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceShaderModuleIdentifierPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineShaderStageModuleIdentifierCreateInfoEXT(_Wrapped, _t.VkPipelineShaderStageModuleIdentifierCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pIdentifier': ('arr', 'identifierSize', c_uint8),
    }

class VkShaderModuleIdentifierEXT(_Wrapped, _t.VkShaderModuleIdentifierEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageCompressionControlEXT(_Wrapped, _t.VkImageCompressionControlEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pFixedRateFlags': ('arr', 'compressionControlPlaneCount', c_uint32),
    }

class VkPhysicalDeviceImageCompressionControlFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceImageCompressionControlFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageCompressionPropertiesEXT(_Wrapped, _t.VkImageCompressionPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageCompressionControlSwapchainFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceImageCompressionControlSwapchainFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageSubresource2(_Wrapped, _t.VkImageSubresource2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkImageSubresource2KHR = _t.VkImageSubresource2KHR
VkImageSubresource2EXT = _t.VkImageSubresource2EXT
class VkSubresourceLayout2(_Wrapped, _t.VkSubresourceLayout2):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSubresourceLayout2KHR = _t.VkSubresourceLayout2KHR
VkSubresourceLayout2EXT = _t.VkSubresourceLayout2EXT
class VkRenderPassCreationControlEXT(_Wrapped, _t.VkRenderPassCreationControlEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkRenderPassCreationFeedbackInfoEXT = _t.VkRenderPassCreationFeedbackInfoEXT
class VkRenderPassCreationFeedbackCreateInfoEXT(_Wrapped, _t.VkRenderPassCreationFeedbackCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRenderPassFeedback': ('ref', None, _t.VkRenderPassCreationFeedbackInfoEXT),
    }

VkRenderPassSubpassFeedbackInfoEXT = _t.VkRenderPassSubpassFeedbackInfoEXT
class VkRenderPassSubpassFeedbackCreateInfoEXT(_Wrapped, _t.VkRenderPassSubpassFeedbackCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSubpassFeedback': ('ref', None, _t.VkRenderPassSubpassFeedbackInfoEXT),
    }

class VkPhysicalDeviceSubpassMergeFeedbackFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceSubpassMergeFeedbackFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMicromapBuildInfoEXT(_Wrapped, _t.VkMicromapBuildInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pUsageCounts': ('arr', 'usageCountsCount', _t.VkMicromapUsageEXT),
        'ppUsageCounts': ('ptrs', 'usageCountsCount', _t.VkMicromapUsageEXT),
    }

class VkAccelerationStructureGeometryMicromapDataKHR(_Wrapped, _t.VkAccelerationStructureGeometryMicromapDataKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pUsageCounts': ('arr', 'usageCountsCount', _t.VkMicromapUsageKHR),
        'ppUsageCounts': ('ptrs', 'usageCountsCount', _t.VkMicromapUsageKHR),
    }

class VkMicromapCreateInfoEXT(_Wrapped, _t.VkMicromapCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMicromapVersionInfoEXT(_Wrapped, _t.VkMicromapVersionInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVersionData': ('arr', None, c_uint8),
    }

class VkCopyMicromapInfoEXT(_Wrapped, _t.VkCopyMicromapInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyMicromapToMemoryInfoEXT(_Wrapped, _t.VkCopyMicromapToMemoryInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyMemoryToMicromapInfoEXT(_Wrapped, _t.VkCopyMemoryToMicromapInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMicromapBuildSizesInfoEXT(_Wrapped, _t.VkMicromapBuildSizesInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMicromapUsageKHR = _t.VkMicromapUsageKHR
VkMicromapUsageEXT = _t.VkMicromapUsageEXT
VkMicromapTriangleKHR = _t.VkMicromapTriangleKHR
VkMicromapTriangleEXT = _t.VkMicromapTriangleEXT
class VkPhysicalDeviceOpacityMicromapFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceOpacityMicromapFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceOpacityMicromapFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceOpacityMicromapFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceOpacityMicromapPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceOpacityMicromapPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceOpacityMicromapPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceOpacityMicromapPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureTrianglesOpacityMicromapKHR(_Wrapped, _t.VkAccelerationStructureTrianglesOpacityMicromapKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureTrianglesOpacityMicromapEXT(_Wrapped, _t.VkAccelerationStructureTrianglesOpacityMicromapEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pUsageCounts': ('arr', 'usageCountsCount', _t.VkMicromapUsageEXT),
        'ppUsageCounts': ('ptrs', 'usageCountsCount', _t.VkMicromapUsageEXT),
    }

class VkPhysicalDeviceDisplacementMicromapFeaturesNV(_Wrapped, _t.VkPhysicalDeviceDisplacementMicromapFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDisplacementMicromapPropertiesNV(_Wrapped, _t.VkPhysicalDeviceDisplacementMicromapPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureTrianglesDisplacementMicromapNV(_Wrapped, _t.VkAccelerationStructureTrianglesDisplacementMicromapNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pUsageCounts': ('arr', 'usageCountsCount', _t.VkMicromapUsageEXT),
        'ppUsageCounts': ('ptrs', 'usageCountsCount', _t.VkMicromapUsageEXT),
    }

class VkPipelinePropertiesIdentifierEXT(_Wrapped, _t.VkPipelinePropertiesIdentifierEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePipelinePropertiesFeaturesEXT(_Wrapped, _t.VkPhysicalDevicePipelinePropertiesFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderEarlyAndLateFragmentTestsFeaturesAMD(_Wrapped, _t.VkPhysicalDeviceShaderEarlyAndLateFragmentTestsFeaturesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderEarlyAndLateFragmentTestsFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderEarlyAndLateFragmentTestsFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalMemoryAcquireUnmodifiedEXT(_Wrapped, _t.VkExternalMemoryAcquireUnmodifiedEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalObjectCreateInfoEXT(_Wrapped, _t.VkExportMetalObjectCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalObjectsInfoEXT(_Wrapped, _t.VkExportMetalObjectsInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalDeviceInfoEXT(_Wrapped, _t.VkExportMetalDeviceInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalCommandQueueInfoEXT(_Wrapped, _t.VkExportMetalCommandQueueInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalBufferInfoEXT(_Wrapped, _t.VkExportMetalBufferInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMetalBufferInfoEXT(_Wrapped, _t.VkImportMetalBufferInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalTextureInfoEXT(_Wrapped, _t.VkExportMetalTextureInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMetalTextureInfoEXT(_Wrapped, _t.VkImportMetalTextureInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalIOSurfaceInfoEXT(_Wrapped, _t.VkExportMetalIOSurfaceInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMetalIOSurfaceInfoEXT(_Wrapped, _t.VkImportMetalIOSurfaceInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExportMetalSharedEventInfoEXT(_Wrapped, _t.VkExportMetalSharedEventInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportMetalSharedEventInfoEXT(_Wrapped, _t.VkImportMetalSharedEventInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceNonSeamlessCubeMapFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceNonSeamlessCubeMapFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePipelineRobustnessFeatures(_Wrapped, _t.VkPhysicalDevicePipelineRobustnessFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePipelineRobustnessFeaturesEXT = _t.VkPhysicalDevicePipelineRobustnessFeaturesEXT
class VkPipelineRobustnessCreateInfo(_Wrapped, _t.VkPipelineRobustnessCreateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPipelineRobustnessCreateInfoEXT = _t.VkPipelineRobustnessCreateInfoEXT
class VkPhysicalDevicePipelineRobustnessProperties(_Wrapped, _t.VkPhysicalDevicePipelineRobustnessProperties):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePipelineRobustnessPropertiesEXT = _t.VkPhysicalDevicePipelineRobustnessPropertiesEXT
class VkImageViewSampleWeightCreateInfoQCOM(_Wrapped, _t.VkImageViewSampleWeightCreateInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderMultipleWaitQueuesFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceShaderMultipleWaitQueuesFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderMultipleWaitQueuesPropertiesQCOM(_Wrapped, _t.VkPhysicalDeviceShaderMultipleWaitQueuesPropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageProcessingFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceImageProcessingFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageProcessingPropertiesQCOM(_Wrapped, _t.VkPhysicalDeviceImageProcessingPropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTilePropertiesFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceTilePropertiesFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTilePropertiesQCOM(_Wrapped, _t.VkTilePropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTileMemoryBindInfoQCOM(_Wrapped, _t.VkTileMemoryBindInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceAmigoProfilingFeaturesSEC(_Wrapped, _t.VkPhysicalDeviceAmigoProfilingFeaturesSEC):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAmigoProfilingSubmitInfoSEC(_Wrapped, _t.VkAmigoProfilingSubmitInfoSEC):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceAttachmentFeedbackLoopLayoutFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceAttachmentFeedbackLoopLayoutFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDepthClampZeroOneFeaturesEXT = _t.VkPhysicalDeviceDepthClampZeroOneFeaturesEXT
class VkAttachmentFeedbackLoopInfoEXT(_Wrapped, _t.VkAttachmentFeedbackLoopInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceAddressBindingReportFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceAddressBindingReportFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderingAttachmentFlagsInfoKHR(_Wrapped, _t.VkRenderingAttachmentFlagsInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkResolveImageModeInfoKHR(_Wrapped, _t.VkResolveImageModeInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceAddressBindingCallbackDataEXT(_Wrapped, _t.VkDeviceAddressBindingCallbackDataEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceOpticalFlowFeaturesNV(_Wrapped, _t.VkPhysicalDeviceOpticalFlowFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceOpticalFlowPropertiesNV(_Wrapped, _t.VkPhysicalDeviceOpticalFlowPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpticalFlowImageFormatInfoNV(_Wrapped, _t.VkOpticalFlowImageFormatInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpticalFlowImageFormatPropertiesNV(_Wrapped, _t.VkOpticalFlowImageFormatPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpticalFlowSessionCreateInfoNV(_Wrapped, _t.VkOpticalFlowSessionCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpticalFlowSessionCreatePrivateDataInfoNV(_Wrapped, _t.VkOpticalFlowSessionCreatePrivateDataInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpticalFlowExecuteInfoNV(_Wrapped, _t.VkOpticalFlowExecuteInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkRect2D),
    }

class VkPhysicalDeviceFaultFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceFaultFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDeviceFaultAddressInfoKHR = _t.VkDeviceFaultAddressInfoKHR
VkDeviceFaultAddressInfoEXT = _t.VkDeviceFaultAddressInfoEXT
VkDeviceFaultVendorInfoKHR = _t.VkDeviceFaultVendorInfoKHR
VkDeviceFaultVendorInfoEXT = _t.VkDeviceFaultVendorInfoEXT
class VkDeviceFaultInfoKHR(_Wrapped, _t.VkDeviceFaultInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceFaultDebugInfoKHR(_Wrapped, _t.VkDeviceFaultDebugInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVendorBinaryData': ('bytes', 'vendorBinarySize', None),
    }

class VkDeviceFaultCountsEXT(_Wrapped, _t.VkDeviceFaultCountsEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceFaultInfoEXT(_Wrapped, _t.VkDeviceFaultInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pAddressInfos': ('ref', None, _t.VkDeviceFaultAddressInfoKHR),
        'pVendorInfos': ('ref', None, _t.VkDeviceFaultVendorInfoKHR),
    }

VkDeviceFaultVendorBinaryHeaderVersionOneKHR = _t.VkDeviceFaultVendorBinaryHeaderVersionOneKHR
VkDeviceFaultVendorBinaryHeaderVersionOneEXT = _t.VkDeviceFaultVendorBinaryHeaderVersionOneEXT
class VkPhysicalDeviceFaultFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceFaultFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFaultPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceFaultPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesEXT = _t.VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesEXT
class VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDepthBiasInfoEXT(_Wrapped, _t.VkDepthBiasInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDepthBiasRepresentationInfoEXT(_Wrapped, _t.VkDepthBiasRepresentationInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDecompressMemoryRegionNV = _t.VkDecompressMemoryRegionNV
VkDecompressMemoryRegionEXT = _t.VkDecompressMemoryRegionEXT
class VkDecompressMemoryInfoEXT(_Wrapped, _t.VkDecompressMemoryInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkDecompressMemoryRegionEXT),
    }

class VkPhysicalDeviceShaderCoreBuiltinsPropertiesARM(_Wrapped, _t.VkPhysicalDeviceShaderCoreBuiltinsPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderCoreBuiltinsFeaturesARM(_Wrapped, _t.VkPhysicalDeviceShaderCoreBuiltinsFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFrameBoundaryEXT(_Wrapped, _t.VkFrameBoundaryEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pImages': ('arr', 'imageCount', VkImage),
        'pBuffers': ('arr', 'bufferCount', VkBuffer),
        'pTag': ('bytes', 'tagSize', None),
    }

class VkPhysicalDeviceFrameBoundaryFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceFrameBoundaryFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDynamicRenderingUnusedAttachmentsFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDynamicRenderingUnusedAttachmentsFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceInternallySynchronizedQueuesFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceInternallySynchronizedQueuesFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfacePresentModeKHR(_Wrapped, _t.VkSurfacePresentModeKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSurfacePresentModeEXT = _t.VkSurfacePresentModeEXT
class VkSurfacePresentScalingCapabilitiesKHR(_Wrapped, _t.VkSurfacePresentScalingCapabilitiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSurfacePresentScalingCapabilitiesEXT = _t.VkSurfacePresentScalingCapabilitiesEXT
class VkSurfacePresentModeCompatibilityKHR(_Wrapped, _t.VkSurfacePresentModeCompatibilityKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentModes': ('arr', 'presentModeCount', c_int32),
    }

VkSurfacePresentModeCompatibilityEXT = _t.VkSurfacePresentModeCompatibilityEXT
class VkPhysicalDeviceSwapchainMaintenance1FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceSwapchainMaintenance1FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceSwapchainMaintenance1FeaturesEXT = _t.VkPhysicalDeviceSwapchainMaintenance1FeaturesEXT
class VkSwapchainPresentFenceInfoKHR(_Wrapped, _t.VkSwapchainPresentFenceInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pFences': ('arr', 'swapchainCount', VkFence),
    }

VkSwapchainPresentFenceInfoEXT = _t.VkSwapchainPresentFenceInfoEXT
class VkSwapchainPresentModesCreateInfoKHR(_Wrapped, _t.VkSwapchainPresentModesCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentModes': ('arr', 'presentModeCount', c_int32),
    }

VkSwapchainPresentModesCreateInfoEXT = _t.VkSwapchainPresentModesCreateInfoEXT
class VkSwapchainPresentModeInfoKHR(_Wrapped, _t.VkSwapchainPresentModeInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentModes': ('arr', 'swapchainCount', c_int32),
    }

VkSwapchainPresentModeInfoEXT = _t.VkSwapchainPresentModeInfoEXT
class VkSwapchainPresentScalingCreateInfoKHR(_Wrapped, _t.VkSwapchainPresentScalingCreateInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkSwapchainPresentScalingCreateInfoEXT = _t.VkSwapchainPresentScalingCreateInfoEXT
class VkReleaseSwapchainImagesInfoKHR(_Wrapped, _t.VkReleaseSwapchainImagesInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pImageIndices': ('arr', 'imageIndexCount', c_uint32),
    }

VkReleaseSwapchainImagesInfoEXT = _t.VkReleaseSwapchainImagesInfoEXT
class VkPhysicalDeviceDepthBiasControlFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDepthBiasControlFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingInvocationReorderFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceRayTracingInvocationReorderFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingInvocationReorderFeaturesNV(_Wrapped, _t.VkPhysicalDeviceRayTracingInvocationReorderFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingInvocationReorderPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceRayTracingInvocationReorderPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingInvocationReorderPropertiesNV(_Wrapped, _t.VkPhysicalDeviceRayTracingInvocationReorderPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExtendedSparseAddressSpaceFeaturesNV(_Wrapped, _t.VkPhysicalDeviceExtendedSparseAddressSpaceFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExtendedSparseAddressSpacePropertiesNV(_Wrapped, _t.VkPhysicalDeviceExtendedSparseAddressSpacePropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDirectDriverLoadingInfoLUNARG(_Wrapped, _t.VkDirectDriverLoadingInfoLUNARG):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pfnGetInstanceProcAddr': ('cb', None, _t.PFN_vkGetInstanceProcAddrLUNARG),
    }

class VkDirectDriverLoadingListLUNARG(_Wrapped, _t.VkDirectDriverLoadingListLUNARG):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDrivers': ('arr', 'driverCount', _t.VkDirectDriverLoadingInfoLUNARG),
    }

class VkPhysicalDeviceMultiviewPerViewViewportsFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceMultiviewPerViewViewportsFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRayTracingPositionFetchFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceRayTracingPositionFetchFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceImageSubresourceInfo(_Wrapped, _t.VkDeviceImageSubresourceInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCreateInfo': ('ref', None, _t.VkImageCreateInfo),
        'pSubresource': ('ref', None, _t.VkImageSubresource2),
    }

VkDeviceImageSubresourceInfoKHR = _t.VkDeviceImageSubresourceInfoKHR
class VkPhysicalDeviceShaderCorePropertiesARM(_Wrapped, _t.VkPhysicalDeviceShaderCorePropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultiviewPerViewRenderAreasFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceMultiviewPerViewRenderAreasFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMultiviewPerViewRenderAreasRenderPassBeginInfoQCOM(_Wrapped, _t.VkMultiviewPerViewRenderAreasRenderPassBeginInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPerViewRenderAreas': ('arr', 'perViewRenderAreaCount', _t.VkRect2D),
    }

class VkQueryLowLatencySupportNV(_Wrapped, _t.VkQueryLowLatencySupportNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryMapInfo(_Wrapped, _t.VkMemoryMapInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryMapInfoKHR = _t.VkMemoryMapInfoKHR
class VkMemoryUnmapInfo(_Wrapped, _t.VkMemoryUnmapInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkMemoryUnmapInfoKHR = _t.VkMemoryUnmapInfoKHR
class VkPhysicalDeviceShaderObjectFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderObjectFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderObjectPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceShaderObjectPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkShaderCreateInfoEXT(_Wrapped, _t.VkShaderCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCode': ('bytes', 'codeSize', None),
        'pName': ('str', None, None),
        'pSetLayouts': ('arr', 'setLayoutCount', VkDescriptorSetLayout),
        'pPushConstantRanges': ('arr', 'pushConstantRangeCount', _t.VkPushConstantRange),
        'pSpecializationInfo': ('ref', None, _t.VkSpecializationInfo),
    }

class VkPhysicalDeviceShaderTileImageFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderTileImageFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderTileImagePropertiesEXT(_Wrapped, _t.VkPhysicalDeviceShaderTileImagePropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportScreenBufferInfoQNX(_Wrapped, _t.VkImportScreenBufferInfoQNX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkScreenBufferPropertiesQNX(_Wrapped, _t.VkScreenBufferPropertiesQNX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkScreenBufferFormatPropertiesQNX(_Wrapped, _t.VkScreenBufferFormatPropertiesQNX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalFormatQNX(_Wrapped, _t.VkExternalFormatQNX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalMemoryScreenBufferFeaturesQNX(_Wrapped, _t.VkPhysicalDeviceExternalMemoryScreenBufferFeaturesQNX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCooperativeMatrixPropertiesKHR(_Wrapped, _t.VkCooperativeMatrixPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixInfo2EXT(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixInfo2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCooperativeMatrixProperties2EXT(_Wrapped, _t.VkCooperativeMatrixProperties2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixConversionFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixConversionFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderEnqueuePropertiesAMDX(_Wrapped, _t.VkPhysicalDeviceShaderEnqueuePropertiesAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderEnqueueFeaturesAMDX(_Wrapped, _t.VkPhysicalDeviceShaderEnqueueFeaturesAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExecutionGraphPipelineCreateInfoAMDX(_Wrapped, _t.VkExecutionGraphPipelineCreateInfoAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStages': ('arr', 'stageCount', _t.VkPipelineShaderStageCreateInfo),
        'pLibraryInfo': ('ref', None, _t.VkPipelineLibraryCreateInfoKHR),
    }

class VkPipelineShaderStageNodeCreateInfoAMDX(_Wrapped, _t.VkPipelineShaderStageNodeCreateInfoAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pName': ('str', None, None),
    }

class VkExecutionGraphPipelineScratchSizeAMDX(_Wrapped, _t.VkExecutionGraphPipelineScratchSizeAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDispatchGraphInfoAMDX = _t.VkDispatchGraphInfoAMDX
VkDispatchGraphCountInfoAMDX = _t.VkDispatchGraphCountInfoAMDX
class VkPhysicalDeviceAntiLagFeaturesAMD(_Wrapped, _t.VkPhysicalDeviceAntiLagFeaturesAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAntiLagDataAMD(_Wrapped, _t.VkAntiLagDataAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentationInfo': ('ref', None, _t.VkAntiLagPresentationInfoAMD),
    }

class VkAntiLagPresentationInfoAMD(_Wrapped, _t.VkAntiLagPresentationInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindMemoryStatus(_Wrapped, _t.VkBindMemoryStatus):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTileMemoryHeapFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceTileMemoryHeapFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTileMemoryHeapPropertiesQCOM(_Wrapped, _t.VkPhysicalDeviceTileMemoryHeapPropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTileMemorySizeInfoQCOM(_Wrapped, _t.VkTileMemorySizeInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTileMemoryRequirementsQCOM(_Wrapped, _t.VkTileMemoryRequirementsQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkBindMemoryStatusKHR = _t.VkBindMemoryStatusKHR
class VkBindDescriptorSetsInfo(_Wrapped, _t.VkBindDescriptorSetsInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDescriptorSets': ('arr', 'descriptorSetCount', VkDescriptorSet),
        'pDynamicOffsets': ('arr', 'dynamicOffsetCount', c_uint32),
    }

VkBindDescriptorSetsInfoKHR = _t.VkBindDescriptorSetsInfoKHR
class VkPushConstantsInfo(_Wrapped, _t.VkPushConstantsInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pValues': ('bytes', 'size', None),
    }

VkPushConstantsInfoKHR = _t.VkPushConstantsInfoKHR
class VkPushDescriptorSetInfo(_Wrapped, _t.VkPushDescriptorSetInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDescriptorWrites': ('arr', 'descriptorWriteCount', _t.VkWriteDescriptorSet),
    }

VkPushDescriptorSetInfoKHR = _t.VkPushDescriptorSetInfoKHR
class VkPushDescriptorSetWithTemplateInfo(_Wrapped, _t.VkPushDescriptorSetWithTemplateInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPushDescriptorSetWithTemplateInfoKHR = _t.VkPushDescriptorSetWithTemplateInfoKHR
class VkSetDescriptorBufferOffsetsInfoEXT(_Wrapped, _t.VkSetDescriptorBufferOffsetsInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pBufferIndices': ('arr', 'setCount', c_uint32),
        'pOffsets': ('arr', 'setCount', c_uint64),
    }

class VkBindDescriptorBufferEmbeddedSamplersInfoEXT(_Wrapped, _t.VkBindDescriptorBufferEmbeddedSamplersInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCubicClampFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceCubicClampFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceYcbcrDegammaFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceYcbcrDegammaFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSamplerYcbcrConversionYcbcrDegammaCreateInfoQCOM(_Wrapped, _t.VkSamplerYcbcrConversionYcbcrDegammaCreateInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCubicWeightsFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceCubicWeightsFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSamplerCubicWeightsCreateInfoQCOM(_Wrapped, _t.VkSamplerCubicWeightsCreateInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBlitImageCubicWeightsInfoQCOM(_Wrapped, _t.VkBlitImageCubicWeightsInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageProcessing2FeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceImageProcessing2FeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageProcessing2PropertiesQCOM(_Wrapped, _t.VkPhysicalDeviceImageProcessing2PropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSamplerBlockMatchWindowCreateInfoQCOM(_Wrapped, _t.VkSamplerBlockMatchWindowCreateInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageProcessing3FeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceImageProcessing3FeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorPoolOverallocationFeaturesNV(_Wrapped, _t.VkPhysicalDeviceDescriptorPoolOverallocationFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceLayeredDriverPropertiesMSFT(_Wrapped, _t.VkPhysicalDeviceLayeredDriverPropertiesMSFT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePerStageDescriptorSetFeaturesNV(_Wrapped, _t.VkPhysicalDevicePerStageDescriptorSetFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalFormatResolveFeaturesANDROID(_Wrapped, _t.VkPhysicalDeviceExternalFormatResolveFeaturesANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalFormatResolvePropertiesANDROID(_Wrapped, _t.VkPhysicalDeviceExternalFormatResolvePropertiesANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAndroidHardwareBufferFormatResolvePropertiesANDROID(_Wrapped, _t.VkAndroidHardwareBufferFormatResolvePropertiesANDROID):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkLatencySleepModeInfoNV(_Wrapped, _t.VkLatencySleepModeInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkLatencySleepInfoNV(_Wrapped, _t.VkLatencySleepInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSetLatencyMarkerInfoNV(_Wrapped, _t.VkSetLatencyMarkerInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkGetLatencyMarkerInfoNV(_Wrapped, _t.VkGetLatencyMarkerInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTimings': ('arr', 'timingCount', _t.VkLatencyTimingsFrameReportNV),
    }

class VkLatencyTimingsFrameReportNV(_Wrapped, _t.VkLatencyTimingsFrameReportNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOutOfBandQueueTypeInfoNV(_Wrapped, _t.VkOutOfBandQueueTypeInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkLatencySubmissionPresentIdNV(_Wrapped, _t.VkLatencySubmissionPresentIdNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainLatencyCreateInfoNV(_Wrapped, _t.VkSwapchainLatencyCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkLatencySurfaceCapabilitiesNV(_Wrapped, _t.VkLatencySurfaceCapabilitiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pPresentModes': ('arr', 'presentModeCount', c_int32),
    }

class VkPhysicalDeviceCudaKernelLaunchFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCudaKernelLaunchFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCudaKernelLaunchPropertiesNV(_Wrapped, _t.VkPhysicalDeviceCudaKernelLaunchPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceQueueShaderCoreControlCreateInfoARM(_Wrapped, _t.VkDeviceQueueShaderCoreControlCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSchedulingControlsFeaturesARM(_Wrapped, _t.VkPhysicalDeviceSchedulingControlsFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSchedulingControlsPropertiesARM(_Wrapped, _t.VkPhysicalDeviceSchedulingControlsPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceSchedulingControlsDispatchParametersPropertiesARM(_Wrapped, _t.VkPhysicalDeviceSchedulingControlsDispatchParametersPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDispatchParametersARM(_Wrapped, _t.VkDispatchParametersARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRelaxedLineRasterizationFeaturesIMG(_Wrapped, _t.VkPhysicalDeviceRelaxedLineRasterizationFeaturesIMG):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRenderPassStripedFeaturesARM(_Wrapped, _t.VkPhysicalDeviceRenderPassStripedFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRenderPassStripedPropertiesARM(_Wrapped, _t.VkPhysicalDeviceRenderPassStripedPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderPassStripeInfoARM(_Wrapped, _t.VkRenderPassStripeInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderPassStripeBeginInfoARM(_Wrapped, _t.VkRenderPassStripeBeginInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStripeInfos': ('arr', 'stripeInfoCount', _t.VkRenderPassStripeInfoARM),
    }

class VkRenderPassStripeSubmitInfoARM(_Wrapped, _t.VkRenderPassStripeSubmitInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pStripeSemaphoreInfos': ('arr', 'stripeSemaphoreInfoCount', _t.VkSemaphoreSubmitInfo),
    }

class VkPhysicalDevicePipelineOpacityMicromapFeaturesARM(_Wrapped, _t.VkPhysicalDevicePipelineOpacityMicromapFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderMaximalReconvergenceFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderMaximalReconvergenceFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderSubgroupRotateFeatures(_Wrapped, _t.VkPhysicalDeviceShaderSubgroupRotateFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderSubgroupRotateFeaturesKHR = _t.VkPhysicalDeviceShaderSubgroupRotateFeaturesKHR
class VkPhysicalDeviceShaderExpectAssumeFeatures(_Wrapped, _t.VkPhysicalDeviceShaderExpectAssumeFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderExpectAssumeFeaturesKHR = _t.VkPhysicalDeviceShaderExpectAssumeFeaturesKHR
class VkPhysicalDeviceShaderFloatControls2Features(_Wrapped, _t.VkPhysicalDeviceShaderFloatControls2Features):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceShaderFloatControls2FeaturesKHR = _t.VkPhysicalDeviceShaderFloatControls2FeaturesKHR
class VkPhysicalDeviceDynamicRenderingLocalReadFeatures(_Wrapped, _t.VkPhysicalDeviceDynamicRenderingLocalReadFeatures):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDynamicRenderingLocalReadFeaturesKHR = _t.VkPhysicalDeviceDynamicRenderingLocalReadFeaturesKHR
class VkRenderingAttachmentLocationInfo(_Wrapped, _t.VkRenderingAttachmentLocationInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentLocations': ('arr', 'colorAttachmentCount', c_uint32),
    }

VkRenderingAttachmentLocationInfoKHR = _t.VkRenderingAttachmentLocationInfoKHR
class VkRenderingInputAttachmentIndexInfo(_Wrapped, _t.VkRenderingInputAttachmentIndexInfo):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pColorAttachmentInputIndices': ('arr', 'colorAttachmentCount', c_uint32),
    }

VkRenderingInputAttachmentIndexInfoKHR = _t.VkRenderingInputAttachmentIndexInfoKHR
class VkPhysicalDeviceShaderQuadControlFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderQuadControlFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderAtomicFloat16VectorFeaturesNV(_Wrapped, _t.VkPhysicalDeviceShaderAtomicFloat16VectorFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMapMemoryPlacedFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceMapMemoryPlacedFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMapMemoryPlacedPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceMapMemoryPlacedPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryMapPlacedInfoEXT(_Wrapped, _t.VkMemoryMapPlacedInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderBfloat16FeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderBfloat16FeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceRawAccessChainsFeaturesNV(_Wrapped, _t.VkPhysicalDeviceRawAccessChainsFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCommandBufferInheritanceFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCommandBufferInheritanceFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageAlignmentControlFeaturesMESA(_Wrapped, _t.VkPhysicalDeviceImageAlignmentControlFeaturesMESA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageAlignmentControlPropertiesMESA(_Wrapped, _t.VkPhysicalDeviceImageAlignmentControlPropertiesMESA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageAlignmentControlCreateInfoMESA(_Wrapped, _t.VkImageAlignmentControlCreateInfoMESA):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderReplicatedCompositesFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderReplicatedCompositesFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDevicePresentModeFifoLatestReadyFeaturesEXT = _t.VkPhysicalDevicePresentModeFifoLatestReadyFeaturesEXT
class VkPhysicalDevicePresentModeFifoLatestReadyFeaturesKHR(_Wrapped, _t.VkPhysicalDevicePresentModeFifoLatestReadyFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkDepthClampRangeEXT = _t.VkDepthClampRangeEXT
class VkPhysicalDeviceCooperativeMatrix2FeaturesNV(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrix2FeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrix2PropertiesNV(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrix2PropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCooperativeMatrixFlexibleDimensionsPropertiesNV(_Wrapped, _t.VkCooperativeMatrixFlexibleDimensionsPropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixDecodeVectorFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixDecodeVectorFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceHdrVividFeaturesHUAWEI(_Wrapped, _t.VkPhysicalDeviceHdrVividFeaturesHUAWEI):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceHdrSmpteSt209450FeaturesGOOGLE(_Wrapped, _t.VkPhysicalDeviceHdrSmpteSt209450FeaturesGOOGLE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVertexAttributeRobustnessFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceVertexAttributeRobustnessFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDenseGeometryFormatFeaturesAMDX(_Wrapped, _t.VkPhysicalDeviceDenseGeometryFormatFeaturesAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureDenseGeometryFormatTrianglesDataAMDX(_Wrapped, _t.VkAccelerationStructureDenseGeometryFormatTrianglesDataAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDepthClampZeroOneFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceDepthClampZeroOneFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeVectorFeaturesNV(_Wrapped, _t.VkPhysicalDeviceCooperativeVectorFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeVectorFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceCooperativeVectorFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCooperativeVectorPropertiesEXT(_Wrapped, _t.VkCooperativeVectorPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkCooperativeVectorPropertiesNV = _t.VkCooperativeVectorPropertiesNV
class VkPhysicalDeviceCooperativeVectorPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceCooperativeVectorPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceCooperativeVectorPropertiesNV = _t.VkPhysicalDeviceCooperativeVectorPropertiesNV
class VkConvertCooperativeVectorMatrixInfoEXT(_Wrapped, _t.VkConvertCooperativeVectorMatrixInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkConvertCooperativeVectorMatrixInfoNV = _t.VkConvertCooperativeVectorMatrixInfoNV
class VkPhysicalDeviceTileShadingFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceTileShadingFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTileShadingPropertiesQCOM(_Wrapped, _t.VkPhysicalDeviceTileShadingPropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderPassTileShadingCreateInfoQCOM(_Wrapped, _t.VkRenderPassTileShadingCreateInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerTileBeginInfoQCOM(_Wrapped, _t.VkPerTileBeginInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerTileEndInfoQCOM(_Wrapped, _t.VkPerTileEndInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDispatchTileInfoQCOM(_Wrapped, _t.VkDispatchTileInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMapLayeredPropertiesVALVE(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMapLayeredPropertiesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFragmentDensityMapLayeredFeaturesVALVE(_Wrapped, _t.VkPhysicalDeviceFragmentDensityMapLayeredFeaturesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPipelineFragmentDensityMapLayeredCreateInfoVALVE(_Wrapped, _t.VkPipelineFragmentDensityMapLayeredCreateInfoVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSetPresentConfigNV(_Wrapped, _t.VkSetPresentConfigNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentMeteringFeaturesNV(_Wrapped, _t.VkPhysicalDevicePresentMeteringFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalComputeQueueDeviceCreateInfoNV(_Wrapped, _t.VkExternalComputeQueueDeviceCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalComputeQueueCreateInfoNV(_Wrapped, _t.VkExternalComputeQueueCreateInfoNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalComputeQueueDataParamsNV(_Wrapped, _t.VkExternalComputeQueueDataParamsNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalComputeQueuePropertiesNV(_Wrapped, _t.VkPhysicalDeviceExternalComputeQueuePropertiesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderUniformBufferUnsizedArrayFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderUniformBufferUnsizedArrayFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderMixedFloatDotProductFeaturesVALVE(_Wrapped, _t.VkPhysicalDeviceShaderMixedFloatDotProductFeaturesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePrimitiveRestartIndexFeaturesEXT(_Wrapped, _t.VkPhysicalDevicePrimitiveRestartIndexFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceFormatPackFeaturesARM(_Wrapped, _t.VkPhysicalDeviceFormatPackFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceThrottleHintFeaturesSEC(_Wrapped, _t.VkPhysicalDeviceThrottleHintFeaturesSEC):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkThrottleHintSubmitInfoSEC(_Wrapped, _t.VkThrottleHintSubmitInfoSEC):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorDescriptionARM(_Wrapped, _t.VkTensorDescriptionARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDimensions': ('arr', 'dimensionCount', c_int64),
        'pStrides': ('arr', 'dimensionCount', c_int64),
    }

class VkTensorCreateInfoARM(_Wrapped, _t.VkTensorCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDescription': ('ref', None, _t.VkTensorDescriptionARM),
        'pQueueFamilyIndices': ('arr', 'queueFamilyIndexCount', c_uint32),
    }

class VkTensorViewCreateInfoARM(_Wrapped, _t.VkTensorViewCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorMemoryRequirementsInfoARM(_Wrapped, _t.VkTensorMemoryRequirementsInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindTensorMemoryInfoARM(_Wrapped, _t.VkBindTensorMemoryInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkWriteDescriptorSetTensorARM(_Wrapped, _t.VkWriteDescriptorSetTensorARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTensorViews': ('arr', 'tensorViewCount', VkTensorViewARM),
    }

class VkTensorFormatPropertiesARM(_Wrapped, _t.VkTensorFormatPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTensorPropertiesARM(_Wrapped, _t.VkPhysicalDeviceTensorPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorMemoryBarrierARM(_Wrapped, _t.VkTensorMemoryBarrierARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorDependencyInfoARM(_Wrapped, _t.VkTensorDependencyInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTensorMemoryBarriers': ('arr', 'tensorMemoryBarrierCount', _t.VkTensorMemoryBarrierARM),
    }

class VkPhysicalDeviceTensorFeaturesARM(_Wrapped, _t.VkPhysicalDeviceTensorFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceTensorMemoryRequirementsARM(_Wrapped, _t.VkDeviceTensorMemoryRequirementsARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCreateInfo': ('ref', None, _t.VkTensorCreateInfoARM),
    }

class VkCopyTensorInfoARM(_Wrapped, _t.VkCopyTensorInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkTensorCopyARM),
    }

class VkTensorCopyARM(_Wrapped, _t.VkTensorCopyARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSrcOffset': ('arr', 'dimensionCount', c_uint64),
        'pDstOffset': ('arr', 'dimensionCount', c_uint64),
        'pExtent': ('arr', 'dimensionCount', c_uint64),
    }

class VkMemoryDedicatedAllocateInfoTensorARM(_Wrapped, _t.VkMemoryDedicatedAllocateInfoTensorARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorBufferTensorPropertiesARM(_Wrapped, _t.VkPhysicalDeviceDescriptorBufferTensorPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorBufferTensorFeaturesARM(_Wrapped, _t.VkPhysicalDeviceDescriptorBufferTensorFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorCaptureDescriptorDataInfoARM(_Wrapped, _t.VkTensorCaptureDescriptorDataInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkTensorViewCaptureDescriptorDataInfoARM(_Wrapped, _t.VkTensorViewCaptureDescriptorDataInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorGetTensorInfoARM(_Wrapped, _t.VkDescriptorGetTensorInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkFrameBoundaryTensorsARM(_Wrapped, _t.VkFrameBoundaryTensorsARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pTensors': ('arr', 'tensorCount', VkTensorARM),
    }

class VkPhysicalDeviceExternalTensorInfoARM(_Wrapped, _t.VkPhysicalDeviceExternalTensorInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pDescription': ('ref', None, _t.VkTensorDescriptionARM),
    }

class VkExternalTensorPropertiesARM(_Wrapped, _t.VkExternalTensorPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalMemoryTensorCreateInfoARM(_Wrapped, _t.VkExternalMemoryTensorCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderFloat8FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderFloat8FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSurfaceCreateInfoOHOS(_Wrapped, _t.VkSurfaceCreateInfoOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDataGraphFeaturesARM(_Wrapped, _t.VkPhysicalDeviceDataGraphFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineConstantTensorSemiStructuredSparsityInfoARM(_Wrapped, _t.VkDataGraphPipelineConstantTensorSemiStructuredSparsityInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineConstantARM(_Wrapped, _t.VkDataGraphPipelineConstantARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineResourceInfoARM(_Wrapped, _t.VkDataGraphPipelineResourceInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineResourceInfoImageLayoutARM(_Wrapped, _t.VkDataGraphPipelineResourceInfoImageLayoutARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineCompilerControlCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineCompilerControlCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pVendorOptions': ('str', None, None),
    }

class VkDataGraphPipelineCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pResourceInfos': ('arr', 'resourceInfoCount', _t.VkDataGraphPipelineResourceInfoARM),
    }

class VkDataGraphPipelineShaderModuleCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineShaderModuleCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pName': ('str', None, None),
        'pSpecializationInfo': ('ref', None, _t.VkSpecializationInfo),
        'pConstants': ('arr', 'constantCount', _t.VkDataGraphPipelineConstantARM),
    }

class VkDataGraphPipelineSessionCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineSessionCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineSessionBindPointRequirementsInfoARM(_Wrapped, _t.VkDataGraphPipelineSessionBindPointRequirementsInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineSessionBindPointRequirementARM(_Wrapped, _t.VkDataGraphPipelineSessionBindPointRequirementARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineSessionMemoryRequirementsInfoARM(_Wrapped, _t.VkDataGraphPipelineSessionMemoryRequirementsInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindDataGraphPipelineSessionMemoryInfoARM(_Wrapped, _t.VkBindDataGraphPipelineSessionMemoryInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineInfoARM(_Wrapped, _t.VkDataGraphPipelineInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelinePropertyQueryResultARM(_Wrapped, _t.VkDataGraphPipelinePropertyQueryResultARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pData': ('bytes', 'dataSize', None),
    }

class VkDataGraphPipelineIdentifierCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineIdentifierCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pIdentifier': ('arr', 'identifierSize', c_uint8),
    }

class VkDataGraphPipelineDispatchInfoARM(_Wrapped, _t.VkDataGraphPipelineDispatchInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkPhysicalDeviceDataGraphProcessingEngineARM = _t.VkPhysicalDeviceDataGraphProcessingEngineARM
VkPhysicalDeviceDataGraphOperationSupportARM = _t.VkPhysicalDeviceDataGraphOperationSupportARM
class VkQueueFamilyDataGraphPropertiesARM(_Wrapped, _t.VkQueueFamilyDataGraphPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceQueueFamilyDataGraphProcessingEngineInfoARM(_Wrapped, _t.VkPhysicalDeviceQueueFamilyDataGraphProcessingEngineInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueueFamilyDataGraphProcessingEnginePropertiesARM(_Wrapped, _t.VkQueueFamilyDataGraphProcessingEnginePropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphProcessingEngineCreateInfoARM(_Wrapped, _t.VkDataGraphProcessingEngineCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pProcessingEngines': ('arr', 'processingEngineCount', _t.VkPhysicalDeviceDataGraphProcessingEngineARM),
    }

class VkPhysicalDevicePipelineCacheIncrementalModeFeaturesSEC(_Wrapped, _t.VkPhysicalDevicePipelineCacheIncrementalModeFeaturesSEC):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineBuiltinModelCreateInfoQCOM(_Wrapped, _t.VkDataGraphPipelineBuiltinModelCreateInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pOperation': ('ref', None, _t.VkPhysicalDeviceDataGraphOperationSupportARM),
    }

class VkPhysicalDeviceDataGraphModelFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceDataGraphModelFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderUntypedPointersFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderUntypedPointersFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkNativeBufferOHOS(_Wrapped, _t.VkNativeBufferOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSwapchainImageCreateInfoOHOS(_Wrapped, _t.VkSwapchainImageCreateInfoOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePresentationPropertiesOHOS(_Wrapped, _t.VkPhysicalDevicePresentationPropertiesOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVideoEncodeRgbConversionFeaturesVALVE(_Wrapped, _t.VkPhysicalDeviceVideoEncodeRgbConversionFeaturesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeRgbConversionCapabilitiesVALVE(_Wrapped, _t.VkVideoEncodeRgbConversionCapabilitiesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeProfileRgbConversionInfoVALVE(_Wrapped, _t.VkVideoEncodeProfileRgbConversionInfoVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkVideoEncodeSessionRgbConversionCreateInfoVALVE(_Wrapped, _t.VkVideoEncodeSessionRgbConversionCreateInfoVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShader64BitIndexingFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShader64BitIndexingFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkNativeBufferUsageOHOS(_Wrapped, _t.VkNativeBufferUsageOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkNativeBufferPropertiesOHOS(_Wrapped, _t.VkNativeBufferPropertiesOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkNativeBufferFormatPropertiesOHOS(_Wrapped, _t.VkNativeBufferFormatPropertiesOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImportNativeBufferInfoOHOS(_Wrapped, _t.VkImportNativeBufferInfoOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryGetNativeBufferInfoOHOS(_Wrapped, _t.VkMemoryGetNativeBufferInfoOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkExternalFormatOHOS(_Wrapped, _t.VkExternalFormatOHOS):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerfHintInfoQCOM(_Wrapped, _t.VkPerfHintInfoQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceQueuePerfHintFeaturesQCOM(_Wrapped, _t.VkPhysicalDeviceQueuePerfHintFeaturesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceQueuePerfHintPropertiesQCOM(_Wrapped, _t.VkPhysicalDeviceQueuePerfHintPropertiesQCOM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePerformanceCountersByRegionFeaturesARM(_Wrapped, _t.VkPhysicalDevicePerformanceCountersByRegionFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDevicePerformanceCountersByRegionPropertiesARM(_Wrapped, _t.VkPhysicalDevicePerformanceCountersByRegionPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceCounterARM(_Wrapped, _t.VkPerformanceCounterARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPerformanceCounterDescriptionARM(_Wrapped, _t.VkPerformanceCounterDescriptionARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkRenderPassPerformanceCountersByRegionBeginInfoARM(_Wrapped, _t.VkRenderPassPerformanceCountersByRegionBeginInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pCounterAddresses': ('arr', 'counterAddressCount', c_uint64),
        'pCounterIndices': ('arr', 'counterIndexCount', c_uint32),
    }

class VkComputeOccupancyPriorityParametersNV(_Wrapped, _t.VkComputeOccupancyPriorityParametersNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceComputeOccupancyPriorityFeaturesNV(_Wrapped, _t.VkPhysicalDeviceComputeOccupancyPriorityFeaturesNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderLongVectorFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderLongVectorFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderLongVectorPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceShaderLongVectorPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceTextureCompressionASTC3DFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceTextureCompressionASTC3DFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderSubgroupPartitionedFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderSubgroupPartitionedFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkHostAddressRangeEXT(_Wrapped, _t.VkHostAddressRangeEXT):
    _spec_ = {
        'address': ('bytes', 'size', None),
    }

class VkHostAddressRangeConstEXT(_Wrapped, _t.VkHostAddressRangeConstEXT):
    _spec_ = {
        'address': ('bytes', 'size', None),
    }

class VkTexelBufferDescriptorInfoEXT(_Wrapped, _t.VkTexelBufferDescriptorInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageDescriptorInfoEXT(_Wrapped, _t.VkImageDescriptorInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pView': ('ref', None, _t.VkImageViewCreateInfo),
    }

VkResourceDescriptorDataEXT = _t.VkResourceDescriptorDataEXT
class VkResourceDescriptorInfoEXT(_Wrapped, _t.VkResourceDescriptorInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindHeapInfoEXT(_Wrapped, _t.VkBindHeapInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPushDataInfoEXT(_Wrapped, _t.VkPushDataInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDescriptorMappingSourceConstantOffsetEXT(_Wrapped, _t.VkDescriptorMappingSourceConstantOffsetEXT):
    _spec_ = {
        'pEmbeddedSampler': ('ref', None, _t.VkSamplerCreateInfo),
    }

class VkDescriptorMappingSourcePushIndexEXT(_Wrapped, _t.VkDescriptorMappingSourcePushIndexEXT):
    _spec_ = {
        'pEmbeddedSampler': ('ref', None, _t.VkSamplerCreateInfo),
    }

class VkDescriptorMappingSourceIndirectIndexEXT(_Wrapped, _t.VkDescriptorMappingSourceIndirectIndexEXT):
    _spec_ = {
        'pEmbeddedSampler': ('ref', None, _t.VkSamplerCreateInfo),
    }

class VkDescriptorMappingSourceIndirectIndexArrayEXT(_Wrapped, _t.VkDescriptorMappingSourceIndirectIndexArrayEXT):
    _spec_ = {
        'pEmbeddedSampler': ('ref', None, _t.VkSamplerCreateInfo),
    }

VkDescriptorMappingSourceHeapDataEXT = _t.VkDescriptorMappingSourceHeapDataEXT
class VkDescriptorMappingSourceShaderRecordIndexEXT(_Wrapped, _t.VkDescriptorMappingSourceShaderRecordIndexEXT):
    _spec_ = {
        'pEmbeddedSampler': ('ref', None, _t.VkSamplerCreateInfo),
    }

VkDescriptorMappingSourceIndirectAddressEXT = _t.VkDescriptorMappingSourceIndirectAddressEXT
VkDescriptorMappingSourceDataEXT = _t.VkDescriptorMappingSourceDataEXT
class VkDescriptorSetAndBindingMappingEXT(_Wrapped, _t.VkDescriptorSetAndBindingMappingEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkShaderDescriptorSetAndBindingMappingInfoEXT(_Wrapped, _t.VkShaderDescriptorSetAndBindingMappingInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMappings': ('arr', 'mappingCount', _t.VkDescriptorSetAndBindingMappingEXT),
    }

class VkSamplerCustomBorderColorIndexCreateInfoEXT(_Wrapped, _t.VkSamplerCustomBorderColorIndexCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkOpaqueCaptureDataCreateInfoEXT(_Wrapped, _t.VkOpaqueCaptureDataCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pData': ('ref', None, _t.VkHostAddressRangeConstEXT),
    }

class VkIndirectCommandsLayoutPushDataTokenNV(_Wrapped, _t.VkIndirectCommandsLayoutPushDataTokenNV):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkSubsampledImageFormatPropertiesEXT(_Wrapped, _t.VkSubsampledImageFormatPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderSplitBarrierFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderSplitBarrierFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderSplitBarrierPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceShaderSplitBarrierPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorHeapFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceDescriptorHeapFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDescriptorHeapPropertiesEXT(_Wrapped, _t.VkPhysicalDeviceDescriptorHeapPropertiesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCommandBufferInheritanceDescriptorHeapInfoEXT(_Wrapped, _t.VkCommandBufferInheritanceDescriptorHeapInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pSamplerHeapBindInfo': ('ref', None, _t.VkBindHeapInfoEXT),
        'pResourceHeapBindInfo': ('ref', None, _t.VkBindHeapInfoEXT),
    }

class VkPhysicalDeviceDescriptorHeapTensorPropertiesARM(_Wrapped, _t.VkPhysicalDeviceDescriptorHeapTensorPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderInstrumentationFeaturesARM(_Wrapped, _t.VkPhysicalDeviceShaderInstrumentationFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderInstrumentationPropertiesARM(_Wrapped, _t.VkPhysicalDeviceShaderInstrumentationPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkShaderInstrumentationCreateInfoARM(_Wrapped, _t.VkShaderInstrumentationCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkShaderInstrumentationMetricDescriptionARM(_Wrapped, _t.VkShaderInstrumentationMetricDescriptionARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

VkShaderInstrumentationMetricDataHeaderARM = _t.VkShaderInstrumentationMetricDataHeaderARM
VkDeviceAddressRangeKHR = _t.VkDeviceAddressRangeKHR
VkDeviceAddressRangeEXT = _t.VkDeviceAddressRangeEXT
class VkDeviceMemoryCopyKHR(_Wrapped, _t.VkDeviceMemoryCopyKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyDeviceMemoryInfoKHR(_Wrapped, _t.VkCopyDeviceMemoryInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkDeviceMemoryCopyKHR),
    }

class VkDeviceMemoryImageCopyKHR(_Wrapped, _t.VkDeviceMemoryImageCopyKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkCopyDeviceMemoryImageInfoKHR(_Wrapped, _t.VkCopyDeviceMemoryImageInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pRegions': ('arr', 'regionCount', _t.VkDeviceMemoryImageCopyKHR),
    }

class VkMemoryRangeBarriersInfoKHR(_Wrapped, _t.VkMemoryRangeBarriersInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMemoryRangeBarriers': ('arr', 'memoryRangeBarrierCount', _t.VkMemoryRangeBarrierKHR),
    }

class VkMemoryRangeBarrierKHR(_Wrapped, _t.VkMemoryRangeBarrierKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDeviceAddressCommandsFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceDeviceAddressCommandsFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceVertexAddressBindingUnrestrictedFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceVertexAddressBindingUnrestrictedFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkConditionalRenderingBeginInfo2EXT(_Wrapped, _t.VkConditionalRenderingBeginInfo2EXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkAccelerationStructureCreateInfo2KHR(_Wrapped, _t.VkAccelerationStructureCreateInfo2KHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindIndexBuffer3InfoKHR(_Wrapped, _t.VkBindIndexBuffer3InfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindVertexBuffer3InfoKHR(_Wrapped, _t.VkBindVertexBuffer3InfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDrawIndirect2InfoKHR(_Wrapped, _t.VkDrawIndirect2InfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDrawIndirectCount2InfoKHR(_Wrapped, _t.VkDrawIndirectCount2InfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDispatchIndirect2InfoKHR(_Wrapped, _t.VkDispatchIndirect2InfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBindTransformFeedbackBuffer2InfoEXT(_Wrapped, _t.VkBindTransformFeedbackBuffer2InfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkMemoryMarkerInfoAMD(_Wrapped, _t.VkMemoryMarkerInfoAMD):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderConstantDataFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderConstantDataFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderAbortFeaturesKHR(_Wrapped, _t.VkPhysicalDeviceShaderAbortFeaturesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderAbortPropertiesKHR(_Wrapped, _t.VkPhysicalDeviceShaderAbortPropertiesKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDeviceFaultShaderAbortMessageInfoKHR(_Wrapped, _t.VkDeviceFaultShaderAbortMessageInfoKHR):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pMessageData': ('bytes', 'messageDataSize', None),
    }

VkDataGraphTOSANameQualityARM = _t.VkDataGraphTOSANameQualityARM
class VkQueueFamilyDataGraphTOSAPropertiesARM(_Wrapped, _t.VkQueueFamilyDataGraphTOSAPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pProfiles': ('arr', 'profileCount', _t.VkDataGraphTOSANameQualityARM),
        'pExtensions': ('arr', 'extensionCount', _t.VkDataGraphTOSANameQualityARM),
    }

class VkDataGraphPipelineSingleNodeConnectionARM(_Wrapped, _t.VkDataGraphPipelineSingleNodeConnectionARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceDataGraphOpticalFlowFeaturesARM(_Wrapped, _t.VkPhysicalDeviceDataGraphOpticalFlowFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkQueueFamilyDataGraphOpticalFlowPropertiesARM(_Wrapped, _t.VkQueueFamilyDataGraphOpticalFlowPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphOpticalFlowImageFormatInfoARM(_Wrapped, _t.VkDataGraphOpticalFlowImageFormatInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphOpticalFlowImageFormatPropertiesARM(_Wrapped, _t.VkDataGraphOpticalFlowImageFormatPropertiesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineSingleNodeCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineSingleNodeCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
        'pConnections': ('arr', 'connectionCount', _t.VkDataGraphPipelineSingleNodeConnectionARM),
    }

class VkDataGraphPipelineOpticalFlowCreateInfoARM(_Wrapped, _t.VkDataGraphPipelineOpticalFlowCreateInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkDataGraphPipelineOpticalFlowDispatchInfoARM(_Wrapped, _t.VkDataGraphPipelineOpticalFlowDispatchInfoARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceMultiLevelAccelerationStructureFeaturesAMDX(_Wrapped, _t.VkPhysicalDeviceMultiLevelAccelerationStructureFeaturesAMDX):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceImageTilingControlFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceImageTilingControlFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkImageTilingControlCreateInfoEXT(_Wrapped, _t.VkImageTilingControlCreateInfoEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceShaderOCPMicroscalingTypesFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceShaderOCPMicroscalingTypesFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixMaintenance1FeaturesEXT(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixMaintenance1FeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceBufferDeviceAddressAllocationAlignmentFeaturesVALVE(_Wrapped, _t.VkPhysicalDeviceBufferDeviceAddressAllocationAlignmentFeaturesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceBufferDeviceAddressAllocationAlignmentPropertiesVALVE(_Wrapped, _t.VkPhysicalDeviceBufferDeviceAddressAllocationAlignmentPropertiesVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkBufferDeviceAddressAlignmentAllocateInfoVALVE(_Wrapped, _t.VkBufferDeviceAddressAlignmentAllocateInfoVALVE):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceInfoPropertiesINTEL(_Wrapped, _t.VkPhysicalDeviceInfoPropertiesINTEL):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceCooperativeMatrixLayoutsFeaturesARM(_Wrapped, _t.VkPhysicalDeviceCooperativeMatrixLayoutsFeaturesARM):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

class VkPhysicalDeviceExternalSemaphoreDrmSyncobjFeaturesEXT(_Wrapped, _t.VkPhysicalDeviceExternalSemaphoreDrmSyncobjFeaturesEXT):
    _spec_ = {
        'pNext': ('pnext', None, None),
    }

