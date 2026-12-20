
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from ctypes import *
from .types import *
from .handles import *
from .basetypes import *
from .wrapper import Instance, Device

def check(result, success_codes, cmd_name):
    if result not in success_codes:
        raise RuntimeError(f'Command {cmd_name} failed with result: {result}')
    return result

def vkDestroyInstance(
    instance: Instance,
    pAllocator: VkAllocationCallbacks,
):
    instance.vkDestroyInstance(
        pAllocator,
    )

def vkEnumeratePhysicalDevices(
    instance: Instance,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumeratePhysicalDevices(_count, None), (0, 5), 'vkEnumeratePhysicalDevices')
        if _count.value == 0:
            return []
        _items = (VkPhysicalDevice * _count.value)()
        if check(instance.vkEnumeratePhysicalDevices(_count, _items), (0, 5), 'vkEnumeratePhysicalDevices') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> object:
    _pProperties = VkPhysicalDeviceProperties()
    instance.vkGetPhysicalDeviceProperties(physicalDevice, _pProperties)
    return _pProperties

def vkGetPhysicalDeviceQueueFamilyProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    instance.vkGetPhysicalDeviceQueueFamilyProperties(physicalDevice, _count, None)
    if _count.value == 0:
        return []
    _items = (VkQueueFamilyProperties * _count.value)()
    instance.vkGetPhysicalDeviceQueueFamilyProperties(physicalDevice, _count, _items)
    return list(_items)[:_count.value]

def vkGetPhysicalDeviceMemoryProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> object:
    _pMemoryProperties = VkPhysicalDeviceMemoryProperties()
    instance.vkGetPhysicalDeviceMemoryProperties(physicalDevice, _pMemoryProperties)
    return _pMemoryProperties

def vkGetPhysicalDeviceFeatures(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> object:
    _pFeatures = VkPhysicalDeviceFeatures()
    instance.vkGetPhysicalDeviceFeatures(physicalDevice, _pFeatures)
    return _pFeatures

def vkGetPhysicalDeviceFormatProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    format: c_int32,
) -> object:
    _pFormatProperties = VkFormatProperties()
    instance.vkGetPhysicalDeviceFormatProperties(physicalDevice, format, _pFormatProperties)
    return _pFormatProperties

def vkGetPhysicalDeviceImageFormatProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    format: c_int32,
    type: c_int32,
    tiling: c_int32,
    usage: c_uint32,
    flags: c_uint32,
) -> object:
    _pImageFormatProperties = VkImageFormatProperties()
    _res = check(instance.vkGetPhysicalDeviceImageFormatProperties(physicalDevice, format, type, tiling, usage, flags, _pImageFormatProperties), (0,), 'vkGetPhysicalDeviceImageFormatProperties')
    return _pImageFormatProperties

def vkCreateDevice(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pCreateInfo: VkDeviceCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkDevice:
    pDevice = VkDevice()
    check(
        instance.vkCreateDevice(
            physicalDevice,
            pCreateInfo,
            pAllocator,
            pDevice,
        ), (0,), 'vkCreateDevice'
    )
    return pDevice

def vkDestroyDevice(
    device: Device,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyDevice(
        pAllocator,
    )

def vkEnumerateDeviceLayerProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumerateDeviceLayerProperties(physicalDevice, _count, None), (0, 5), 'vkEnumerateDeviceLayerProperties')
        if _count.value == 0:
            return []
        _items = (VkLayerProperties * _count.value)()
        if check(instance.vkEnumerateDeviceLayerProperties(physicalDevice, _count, _items), (0, 5), 'vkEnumerateDeviceLayerProperties') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkEnumerateDeviceExtensionProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pLayerName: c_char_p,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumerateDeviceExtensionProperties(physicalDevice, pLayerName, _count, None), (0, 5), 'vkEnumerateDeviceExtensionProperties')
        if _count.value == 0:
            return []
        _items = (VkExtensionProperties * _count.value)()
        if check(instance.vkEnumerateDeviceExtensionProperties(physicalDevice, pLayerName, _count, _items), (0, 5), 'vkEnumerateDeviceExtensionProperties') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDeviceQueue(
    device: Device,
    queueFamilyIndex: c_uint32,
    queueIndex: c_uint32,
) -> VkQueue:
    pQueue = VkQueue()
    device.vkGetDeviceQueue(
        queueFamilyIndex,
        queueIndex,
        pQueue,
    )
    return pQueue

def vkQueueSubmit(
    device: Device,
    queue: VkQueue,
    pSubmits: list[VkSubmitInfo],
    fence: VkFence,
) -> int:
    _lens = {len(a) for a in (pSubmits,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkQueueSubmit: pSubmits must have the same length')
    submitCount = _lens.pop() if _lens else 0
    _pSubmits = (VkSubmitInfo * submitCount)(*pSubmits) if pSubmits is not None else None
    return check(device.vkQueueSubmit(queue, submitCount, _pSubmits, fence), (0,), 'vkQueueSubmit')

def vkQueueWaitIdle(
    device: Device,
    queue: VkQueue,
) -> int:
    return check(
        device.vkQueueWaitIdle(
            queue,
        ), (0,), 'vkQueueWaitIdle'
    )

def vkDeviceWaitIdle(
    device: Device,
) -> int:
    return check(
        device.vkDeviceWaitIdle(
        ), (0,), 'vkDeviceWaitIdle'
    )

def vkAllocateMemory(
    device: Device,
    pAllocateInfo: VkMemoryAllocateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkDeviceMemory:
    pMemory = VkDeviceMemory()
    check(
        device.vkAllocateMemory(
            pAllocateInfo,
            pAllocator,
            pMemory,
        ), (0,), 'vkAllocateMemory'
    )
    return pMemory

def vkFreeMemory(
    device: Device,
    memory: VkDeviceMemory,
    pAllocator: VkAllocationCallbacks,
):
    device.vkFreeMemory(
        memory,
        pAllocator,
    )

def vkMapMemory(
    device: Device,
    memory: VkDeviceMemory,
    offset: c_uint64,
    size: c_uint64,
    flags: c_uint32,
    ppData: c_void_p,
) -> int:
    return check(
        device.vkMapMemory(
            memory,
            offset,
            size,
            flags,
            ppData,
        ), (0,), 'vkMapMemory'
    )

def vkUnmapMemory(
    device: Device,
    memory: VkDeviceMemory,
):
    device.vkUnmapMemory(
        memory,
    )

def vkFlushMappedMemoryRanges(
    device: Device,
    pMemoryRanges: list[VkMappedMemoryRange],
) -> int:
    _lens = {len(a) for a in (pMemoryRanges,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkFlushMappedMemoryRanges: pMemoryRanges must have the same length')
    memoryRangeCount = _lens.pop() if _lens else 0
    _pMemoryRanges = (VkMappedMemoryRange * memoryRangeCount)(*pMemoryRanges) if pMemoryRanges is not None else None
    return check(device.vkFlushMappedMemoryRanges(memoryRangeCount, _pMemoryRanges), (0,), 'vkFlushMappedMemoryRanges')

def vkInvalidateMappedMemoryRanges(
    device: Device,
    pMemoryRanges: list[VkMappedMemoryRange],
) -> int:
    _lens = {len(a) for a in (pMemoryRanges,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkInvalidateMappedMemoryRanges: pMemoryRanges must have the same length')
    memoryRangeCount = _lens.pop() if _lens else 0
    _pMemoryRanges = (VkMappedMemoryRange * memoryRangeCount)(*pMemoryRanges) if pMemoryRanges is not None else None
    return check(device.vkInvalidateMappedMemoryRanges(memoryRangeCount, _pMemoryRanges), (0,), 'vkInvalidateMappedMemoryRanges')

def vkGetDeviceMemoryCommitment(
    device: Device,
    memory: VkDeviceMemory,
) -> object:
    _pCommittedMemoryInBytes = c_uint64()
    device.vkGetDeviceMemoryCommitment(memory, _pCommittedMemoryInBytes)
    return _pCommittedMemoryInBytes.value

def vkGetBufferMemoryRequirements(
    device: Device,
    buffer: VkBuffer,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements()
    device.vkGetBufferMemoryRequirements(buffer, _pMemoryRequirements)
    return _pMemoryRequirements

def vkBindBufferMemory(
    device: Device,
    buffer: VkBuffer,
    memory: VkDeviceMemory,
    memoryOffset: c_uint64,
) -> int:
    return check(
        device.vkBindBufferMemory(
            buffer,
            memory,
            memoryOffset,
        ), (0,), 'vkBindBufferMemory'
    )

def vkGetImageMemoryRequirements(
    device: Device,
    image: VkImage,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements()
    device.vkGetImageMemoryRequirements(image, _pMemoryRequirements)
    return _pMemoryRequirements

def vkBindImageMemory(
    device: Device,
    image: VkImage,
    memory: VkDeviceMemory,
    memoryOffset: c_uint64,
) -> int:
    return check(
        device.vkBindImageMemory(
            image,
            memory,
            memoryOffset,
        ), (0,), 'vkBindImageMemory'
    )

def vkGetImageSparseMemoryRequirements(
    device: Device,
    image: VkImage,
) -> list:
    _count = c_uint32(0)
    device.vkGetImageSparseMemoryRequirements(image, _count, None)
    if _count.value == 0:
        return []
    _items = (VkSparseImageMemoryRequirements * _count.value)()
    device.vkGetImageSparseMemoryRequirements(image, _count, _items)
    return list(_items)[:_count.value]

def vkGetPhysicalDeviceSparseImageFormatProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    format: c_int32,
    type: c_int32,
    samples: c_int32,
    usage: c_uint32,
    tiling: c_int32,
) -> list:
    _count = c_uint32(0)
    instance.vkGetPhysicalDeviceSparseImageFormatProperties(physicalDevice, format, type, samples, usage, tiling, _count, None)
    if _count.value == 0:
        return []
    _items = (VkSparseImageFormatProperties * _count.value)()
    instance.vkGetPhysicalDeviceSparseImageFormatProperties(physicalDevice, format, type, samples, usage, tiling, _count, _items)
    return list(_items)[:_count.value]

def vkQueueBindSparse(
    device: Device,
    queue: VkQueue,
    pBindInfo: list[VkBindSparseInfo],
    fence: VkFence,
) -> int:
    _lens = {len(a) for a in (pBindInfo,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkQueueBindSparse: pBindInfo must have the same length')
    bindInfoCount = _lens.pop() if _lens else 0
    _pBindInfo = (VkBindSparseInfo * bindInfoCount)(*pBindInfo) if pBindInfo is not None else None
    return check(device.vkQueueBindSparse(queue, bindInfoCount, _pBindInfo, fence), (0,), 'vkQueueBindSparse')

def vkCreateFence(
    device: Device,
    pCreateInfo: VkFenceCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkFence:
    pFence = VkFence()
    check(
        device.vkCreateFence(
            pCreateInfo,
            pAllocator,
            pFence,
        ), (0,), 'vkCreateFence'
    )
    return pFence

def vkDestroyFence(
    device: Device,
    fence: VkFence,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyFence(
        fence,
        pAllocator,
    )

def vkResetFences(
    device: Device,
    pFences: list[VkFence],
) -> int:
    _lens = {len(a) for a in (pFences,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkResetFences: pFences must have the same length')
    fenceCount = _lens.pop() if _lens else 0
    _pFences = (VkFence * fenceCount)(*pFences) if pFences is not None else None
    return check(device.vkResetFences(fenceCount, _pFences), (0,), 'vkResetFences')

def vkGetFenceStatus(
    device: Device,
    fence: VkFence,
) -> int:
    return check(
        device.vkGetFenceStatus(
            fence,
        ), (0, 1), 'vkGetFenceStatus'
    )

def vkWaitForFences(
    device: Device,
    pFences: list[VkFence],
    waitAll: c_uint32,
    timeout: c_uint64,
) -> int:
    _lens = {len(a) for a in (pFences,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkWaitForFences: pFences must have the same length')
    fenceCount = _lens.pop() if _lens else 0
    _pFences = (VkFence * fenceCount)(*pFences) if pFences is not None else None
    return check(device.vkWaitForFences(fenceCount, _pFences, waitAll, timeout), (0, 2), 'vkWaitForFences')

def vkCreateSemaphore(
    device: Device,
    pCreateInfo: VkSemaphoreCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkSemaphore:
    pSemaphore = VkSemaphore()
    check(
        device.vkCreateSemaphore(
            pCreateInfo,
            pAllocator,
            pSemaphore,
        ), (0,), 'vkCreateSemaphore'
    )
    return pSemaphore

def vkDestroySemaphore(
    device: Device,
    semaphore: VkSemaphore,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroySemaphore(
        semaphore,
        pAllocator,
    )

def vkCreateEvent(
    device: Device,
    pCreateInfo: VkEventCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkEvent:
    pEvent = VkEvent()
    check(
        device.vkCreateEvent(
            pCreateInfo,
            pAllocator,
            pEvent,
        ), (0,), 'vkCreateEvent'
    )
    return pEvent

def vkDestroyEvent(
    device: Device,
    event: VkEvent,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyEvent(
        event,
        pAllocator,
    )

def vkGetEventStatus(
    device: Device,
    event: VkEvent,
) -> int:
    return check(
        device.vkGetEventStatus(
            event,
        ), (3, 4), 'vkGetEventStatus'
    )

def vkSetEvent(
    device: Device,
    event: VkEvent,
) -> int:
    return check(
        device.vkSetEvent(
            event,
        ), (0,), 'vkSetEvent'
    )

def vkResetEvent(
    device: Device,
    event: VkEvent,
) -> int:
    return check(
        device.vkResetEvent(
            event,
        ), (0,), 'vkResetEvent'
    )

def vkCreateQueryPool(
    device: Device,
    pCreateInfo: VkQueryPoolCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkQueryPool:
    pQueryPool = VkQueryPool()
    check(
        device.vkCreateQueryPool(
            pCreateInfo,
            pAllocator,
            pQueryPool,
        ), (0,), 'vkCreateQueryPool'
    )
    return pQueryPool

def vkDestroyQueryPool(
    device: Device,
    queryPool: VkQueryPool,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyQueryPool(
        queryPool,
        pAllocator,
    )

def vkGetQueryPoolResults(
    device: Device,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
    queryCount: c_uint32,
    dataSize: c_size_t,
    pData: c_void_p,
    stride: c_uint64,
    flags: c_uint32,
) -> int:
    return check(
        device.vkGetQueryPoolResults(
            queryPool,
            firstQuery,
            queryCount,
            dataSize,
            pData,
            stride,
            flags,
        ), (0, 1), 'vkGetQueryPoolResults'
    )

def vkResetQueryPool(
    device: Device,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
    queryCount: c_uint32,
):
    device.vkResetQueryPool(
        queryPool,
        firstQuery,
        queryCount,
    )

def vkCreateBuffer(
    device: Device,
    pCreateInfo: VkBufferCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkBuffer:
    pBuffer = VkBuffer()
    check(
        device.vkCreateBuffer(
            pCreateInfo,
            pAllocator,
            pBuffer,
        ), (0,), 'vkCreateBuffer'
    )
    return pBuffer

def vkDestroyBuffer(
    device: Device,
    buffer: VkBuffer,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyBuffer(
        buffer,
        pAllocator,
    )

def vkCreateBufferView(
    device: Device,
    pCreateInfo: VkBufferViewCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkBufferView:
    pView = VkBufferView()
    check(
        device.vkCreateBufferView(
            pCreateInfo,
            pAllocator,
            pView,
        ), (0,), 'vkCreateBufferView'
    )
    return pView

def vkDestroyBufferView(
    device: Device,
    bufferView: VkBufferView,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyBufferView(
        bufferView,
        pAllocator,
    )

def vkCreateImage(
    device: Device,
    pCreateInfo: VkImageCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkImage:
    pImage = VkImage()
    check(
        device.vkCreateImage(
            pCreateInfo,
            pAllocator,
            pImage,
        ), (0,), 'vkCreateImage'
    )
    return pImage

def vkDestroyImage(
    device: Device,
    image: VkImage,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyImage(
        image,
        pAllocator,
    )

def vkGetImageSubresourceLayout(
    device: Device,
    image: VkImage,
    pSubresource: VkImageSubresource,
) -> object:
    _pLayout = VkSubresourceLayout()
    device.vkGetImageSubresourceLayout(image, pSubresource, _pLayout)
    return _pLayout

def vkCreateImageView(
    device: Device,
    pCreateInfo: VkImageViewCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkImageView:
    pView = VkImageView()
    check(
        device.vkCreateImageView(
            pCreateInfo,
            pAllocator,
            pView,
        ), (0,), 'vkCreateImageView'
    )
    return pView

def vkDestroyImageView(
    device: Device,
    imageView: VkImageView,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyImageView(
        imageView,
        pAllocator,
    )

def vkCreateShaderModule(
    device: Device,
    pCreateInfo: VkShaderModuleCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkShaderModule:
    pShaderModule = VkShaderModule()
    check(
        device.vkCreateShaderModule(
            pCreateInfo,
            pAllocator,
            pShaderModule,
        ), (0,), 'vkCreateShaderModule'
    )
    return pShaderModule

def vkDestroyShaderModule(
    device: Device,
    shaderModule: VkShaderModule,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyShaderModule(
        shaderModule,
        pAllocator,
    )

def vkCreatePipelineCache(
    device: Device,
    pCreateInfo: VkPipelineCacheCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkPipelineCache:
    pPipelineCache = VkPipelineCache()
    check(
        device.vkCreatePipelineCache(
            pCreateInfo,
            pAllocator,
            pPipelineCache,
        ), (0,), 'vkCreatePipelineCache'
    )
    return pPipelineCache

def vkDestroyPipelineCache(
    device: Device,
    pipelineCache: VkPipelineCache,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyPipelineCache(
        pipelineCache,
        pAllocator,
    )

def vkGetPipelineCacheData(
    device: Device,
    pipelineCache: VkPipelineCache,
    pDataSize: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetPipelineCacheData(
            pipelineCache,
            pDataSize,
            pData,
        ), (0, 5), 'vkGetPipelineCacheData'
    )

def vkMergePipelineCaches(
    device: Device,
    dstCache: VkPipelineCache,
    pSrcCaches: list[VkPipelineCache],
) -> int:
    _lens = {len(a) for a in (pSrcCaches,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkMergePipelineCaches: pSrcCaches must have the same length')
    srcCacheCount = _lens.pop() if _lens else 0
    _pSrcCaches = (VkPipelineCache * srcCacheCount)(*pSrcCaches) if pSrcCaches is not None else None
    return check(device.vkMergePipelineCaches(dstCache, srcCacheCount, _pSrcCaches), (0,), 'vkMergePipelineCaches')

def vkCreatePipelineBinariesKHR(
    device: Device,
    pCreateInfo: VkPipelineBinaryCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> object:
    _pBinaries = VkPipelineBinaryHandlesInfoKHR()
    _res = check(device.vkCreatePipelineBinariesKHR(pCreateInfo, pAllocator, _pBinaries), (0, 5, 1000483000), 'vkCreatePipelineBinariesKHR')
    return (_pBinaries, _res)

def vkDestroyPipelineBinaryKHR(
    device: Device,
    pipelineBinary: VkPipelineBinaryKHR,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyPipelineBinaryKHR(
        pipelineBinary,
        pAllocator,
    )

def vkGetPipelineKeyKHR(
    device: Device,
    pPipelineCreateInfo: VkPipelineCreateInfoKHR,
) -> object:
    _pPipelineKey = VkPipelineBinaryKeyKHR()
    _res = check(device.vkGetPipelineKeyKHR(pPipelineCreateInfo, _pPipelineKey), (0,), 'vkGetPipelineKeyKHR')
    return _pPipelineKey

def vkGetPipelineBinaryDataKHR(
    device: Device,
    pInfo: VkPipelineBinaryDataInfoKHR,
    pPipelineBinaryDataSize: c_size_t,
    pPipelineBinaryData: c_void_p,
) -> object:
    _pPipelineBinaryKey = VkPipelineBinaryKeyKHR()
    _res = check(device.vkGetPipelineBinaryDataKHR(pInfo, _pPipelineBinaryKey, pPipelineBinaryDataSize, pPipelineBinaryData), (0,), 'vkGetPipelineBinaryDataKHR')
    return _pPipelineBinaryKey

def vkReleaseCapturedPipelineDataKHR(
    device: Device,
    pInfo: VkReleaseCapturedPipelineDataInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> int:
    return check(
        device.vkReleaseCapturedPipelineDataKHR(
            pInfo,
            pAllocator,
        ), (0,), 'vkReleaseCapturedPipelineDataKHR'
    )

def vkCreateGraphicsPipelines(
    device: Device,
    pipelineCache: VkPipelineCache,
    pCreateInfos: list[VkGraphicsPipelineCreateInfo],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateGraphicsPipelines: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkGraphicsPipelineCreateInfo * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pPipelines = (VkPipeline * createInfoCount)()
    check(device.vkCreateGraphicsPipelines(pipelineCache, createInfoCount, _pCreateInfos, pAllocator, _pPipelines), (0, 1000297000), 'vkCreateGraphicsPipelines')
    return list(_pPipelines)

def vkCreateComputePipelines(
    device: Device,
    pipelineCache: VkPipelineCache,
    pCreateInfos: list[VkComputePipelineCreateInfo],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateComputePipelines: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkComputePipelineCreateInfo * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pPipelines = (VkPipeline * createInfoCount)()
    check(device.vkCreateComputePipelines(pipelineCache, createInfoCount, _pCreateInfos, pAllocator, _pPipelines), (0, 1000297000), 'vkCreateComputePipelines')
    return list(_pPipelines)

def vkGetDeviceSubpassShadingMaxWorkgroupSizeHUAWEI(
    device: Device,
    renderpass: VkRenderPass,
) -> object:
    _pMaxWorkgroupSize = VkExtent2D()
    _res = check(device.vkGetDeviceSubpassShadingMaxWorkgroupSizeHUAWEI(renderpass, _pMaxWorkgroupSize), (0,), 'vkGetDeviceSubpassShadingMaxWorkgroupSizeHUAWEI')
    return _pMaxWorkgroupSize

def vkDestroyPipeline(
    device: Device,
    pipeline: VkPipeline,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyPipeline(
        pipeline,
        pAllocator,
    )

def vkCreatePipelineLayout(
    device: Device,
    pCreateInfo: VkPipelineLayoutCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkPipelineLayout:
    pPipelineLayout = VkPipelineLayout()
    check(
        device.vkCreatePipelineLayout(
            pCreateInfo,
            pAllocator,
            pPipelineLayout,
        ), (0,), 'vkCreatePipelineLayout'
    )
    return pPipelineLayout

def vkDestroyPipelineLayout(
    device: Device,
    pipelineLayout: VkPipelineLayout,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyPipelineLayout(
        pipelineLayout,
        pAllocator,
    )

def vkCreateSampler(
    device: Device,
    pCreateInfo: VkSamplerCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkSampler:
    pSampler = VkSampler()
    check(
        device.vkCreateSampler(
            pCreateInfo,
            pAllocator,
            pSampler,
        ), (0,), 'vkCreateSampler'
    )
    return pSampler

def vkDestroySampler(
    device: Device,
    sampler: VkSampler,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroySampler(
        sampler,
        pAllocator,
    )

def vkCreateDescriptorSetLayout(
    device: Device,
    pCreateInfo: VkDescriptorSetLayoutCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkDescriptorSetLayout:
    pSetLayout = VkDescriptorSetLayout()
    check(
        device.vkCreateDescriptorSetLayout(
            pCreateInfo,
            pAllocator,
            pSetLayout,
        ), (0,), 'vkCreateDescriptorSetLayout'
    )
    return pSetLayout

def vkDestroyDescriptorSetLayout(
    device: Device,
    descriptorSetLayout: VkDescriptorSetLayout,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyDescriptorSetLayout(
        descriptorSetLayout,
        pAllocator,
    )

def vkCreateDescriptorPool(
    device: Device,
    pCreateInfo: VkDescriptorPoolCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkDescriptorPool:
    pDescriptorPool = VkDescriptorPool()
    check(
        device.vkCreateDescriptorPool(
            pCreateInfo,
            pAllocator,
            pDescriptorPool,
        ), (0,), 'vkCreateDescriptorPool'
    )
    return pDescriptorPool

def vkDestroyDescriptorPool(
    device: Device,
    descriptorPool: VkDescriptorPool,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyDescriptorPool(
        descriptorPool,
        pAllocator,
    )

def vkResetDescriptorPool(
    device: Device,
    descriptorPool: VkDescriptorPool,
    flags: c_uint32,
) -> int:
    return check(
        device.vkResetDescriptorPool(
            descriptorPool,
            flags,
        ), (0,), 'vkResetDescriptorPool'
    )

def vkAllocateDescriptorSets(
    device: Device,
    pAllocateInfo: VkDescriptorSetAllocateInfo,
) -> list:
    _count = getattr(pAllocateInfo, 'contents', pAllocateInfo).descriptorSetCount
    _pDescriptorSets = (VkDescriptorSet * _count)()
    check(device.vkAllocateDescriptorSets(pAllocateInfo, _pDescriptorSets), (0,), 'vkAllocateDescriptorSets')
    return list(_pDescriptorSets)

def vkFreeDescriptorSets(
    device: Device,
    descriptorPool: VkDescriptorPool,
    pDescriptorSets: list[VkDescriptorSet],
) -> int:
    _lens = {len(a) for a in (pDescriptorSets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkFreeDescriptorSets: pDescriptorSets must have the same length')
    descriptorSetCount = _lens.pop() if _lens else 0
    _pDescriptorSets = (VkDescriptorSet * descriptorSetCount)(*pDescriptorSets) if pDescriptorSets is not None else None
    return check(device.vkFreeDescriptorSets(descriptorPool, descriptorSetCount, _pDescriptorSets), (0,), 'vkFreeDescriptorSets')

def vkUpdateDescriptorSets(
    device: Device,
    pDescriptorWrites: list[VkWriteDescriptorSet],
    pDescriptorCopies: list[VkCopyDescriptorSet],
):
    _lens = {len(a) for a in (pDescriptorWrites,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkUpdateDescriptorSets: pDescriptorWrites must have the same length')
    descriptorWriteCount = _lens.pop() if _lens else 0
    _pDescriptorWrites = (VkWriteDescriptorSet * descriptorWriteCount)(*pDescriptorWrites) if pDescriptorWrites is not None else None
    _lens = {len(a) for a in (pDescriptorCopies,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkUpdateDescriptorSets: pDescriptorCopies must have the same length')
    descriptorCopyCount = _lens.pop() if _lens else 0
    _pDescriptorCopies = (VkCopyDescriptorSet * descriptorCopyCount)(*pDescriptorCopies) if pDescriptorCopies is not None else None
    device.vkUpdateDescriptorSets(descriptorWriteCount, _pDescriptorWrites, descriptorCopyCount, _pDescriptorCopies)

def vkCreateFramebuffer(
    device: Device,
    pCreateInfo: VkFramebufferCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkFramebuffer:
    pFramebuffer = VkFramebuffer()
    check(
        device.vkCreateFramebuffer(
            pCreateInfo,
            pAllocator,
            pFramebuffer,
        ), (0,), 'vkCreateFramebuffer'
    )
    return pFramebuffer

def vkDestroyFramebuffer(
    device: Device,
    framebuffer: VkFramebuffer,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyFramebuffer(
        framebuffer,
        pAllocator,
    )

def vkCreateRenderPass(
    device: Device,
    pCreateInfo: VkRenderPassCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkRenderPass:
    pRenderPass = VkRenderPass()
    check(
        device.vkCreateRenderPass(
            pCreateInfo,
            pAllocator,
            pRenderPass,
        ), (0,), 'vkCreateRenderPass'
    )
    return pRenderPass

def vkDestroyRenderPass(
    device: Device,
    renderPass: VkRenderPass,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyRenderPass(
        renderPass,
        pAllocator,
    )

def vkGetRenderAreaGranularity(
    device: Device,
    renderPass: VkRenderPass,
) -> object:
    _pGranularity = VkExtent2D()
    device.vkGetRenderAreaGranularity(renderPass, _pGranularity)
    return _pGranularity

def vkGetRenderingAreaGranularity(
    device: Device,
    pRenderingAreaInfo: VkRenderingAreaInfo,
) -> object:
    _pGranularity = VkExtent2D()
    device.vkGetRenderingAreaGranularity(pRenderingAreaInfo, _pGranularity)
    return _pGranularity

def vkCreateCommandPool(
    device: Device,
    pCreateInfo: VkCommandPoolCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkCommandPool:
    pCommandPool = VkCommandPool()
    check(
        device.vkCreateCommandPool(
            pCreateInfo,
            pAllocator,
            pCommandPool,
        ), (0,), 'vkCreateCommandPool'
    )
    return pCommandPool

def vkDestroyCommandPool(
    device: Device,
    commandPool: VkCommandPool,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyCommandPool(
        commandPool,
        pAllocator,
    )

def vkResetCommandPool(
    device: Device,
    commandPool: VkCommandPool,
    flags: c_uint32,
) -> int:
    return check(
        device.vkResetCommandPool(
            commandPool,
            flags,
        ), (0,), 'vkResetCommandPool'
    )

def vkAllocateCommandBuffers(
    device: Device,
    pAllocateInfo: VkCommandBufferAllocateInfo,
) -> list:
    _count = getattr(pAllocateInfo, 'contents', pAllocateInfo).commandBufferCount
    _pCommandBuffers = (VkCommandBuffer * _count)()
    check(device.vkAllocateCommandBuffers(pAllocateInfo, _pCommandBuffers), (0,), 'vkAllocateCommandBuffers')
    return list(_pCommandBuffers)

def vkFreeCommandBuffers(
    device: Device,
    commandPool: VkCommandPool,
    pCommandBuffers: list[VkCommandBuffer],
):
    _lens = {len(a) for a in (pCommandBuffers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkFreeCommandBuffers: pCommandBuffers must have the same length')
    commandBufferCount = _lens.pop() if _lens else 0
    _pCommandBuffers = (VkCommandBuffer * commandBufferCount)(*pCommandBuffers) if pCommandBuffers is not None else None
    device.vkFreeCommandBuffers(commandPool, commandBufferCount, _pCommandBuffers)

def vkBeginCommandBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBeginInfo: VkCommandBufferBeginInfo,
) -> int:
    return check(
        device.vkBeginCommandBuffer(
            commandBuffer,
            pBeginInfo,
        ), (0,), 'vkBeginCommandBuffer'
    )

def vkEndCommandBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
) -> int:
    return check(
        device.vkEndCommandBuffer(
            commandBuffer,
        ), (0,), 'vkEndCommandBuffer'
    )

def vkResetCommandBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    flags: c_uint32,
) -> int:
    return check(
        device.vkResetCommandBuffer(
            commandBuffer,
            flags,
        ), (0,), 'vkResetCommandBuffer'
    )

def vkCmdBindPipeline(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    pipeline: VkPipeline,
):
    device.vkCmdBindPipeline(
        commandBuffer,
        pipelineBindPoint,
        pipeline,
    )

def vkCmdSetPrimitiveRestartIndexEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    primitiveRestartIndex: c_uint32,
):
    device.vkCmdSetPrimitiveRestartIndexEXT(
        commandBuffer,
        primitiveRestartIndex,
    )

def vkCmdSetAttachmentFeedbackLoopEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    aspectMask: c_uint32,
):
    device.vkCmdSetAttachmentFeedbackLoopEnableEXT(
        commandBuffer,
        aspectMask,
    )

def vkCmdSetViewport(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstViewport: c_uint32,
    pViewports: list[VkViewport],
):
    _lens = {len(a) for a in (pViewports,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetViewport: pViewports must have the same length')
    viewportCount = _lens.pop() if _lens else 0
    _pViewports = (VkViewport * viewportCount)(*pViewports) if pViewports is not None else None
    device.vkCmdSetViewport(commandBuffer, firstViewport, viewportCount, _pViewports)

def vkCmdSetScissor(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstScissor: c_uint32,
    pScissors: list[VkRect2D],
):
    _lens = {len(a) for a in (pScissors,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetScissor: pScissors must have the same length')
    scissorCount = _lens.pop() if _lens else 0
    _pScissors = (VkRect2D * scissorCount)(*pScissors) if pScissors is not None else None
    device.vkCmdSetScissor(commandBuffer, firstScissor, scissorCount, _pScissors)

def vkCmdSetLineWidth(
    device: Device,
    commandBuffer: VkCommandBuffer,
    lineWidth: c_float,
):
    device.vkCmdSetLineWidth(
        commandBuffer,
        lineWidth,
    )

def vkCmdSetDepthBias(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthBiasConstantFactor: c_float,
    depthBiasClamp: c_float,
    depthBiasSlopeFactor: c_float,
):
    device.vkCmdSetDepthBias(
        commandBuffer,
        depthBiasConstantFactor,
        depthBiasClamp,
        depthBiasSlopeFactor,
    )

def vkCmdSetBlendConstants(
    device: Device,
    commandBuffer: VkCommandBuffer,
    blendConstants: c_float,
):
    device.vkCmdSetBlendConstants(
        commandBuffer,
        blendConstants,
    )

def vkCmdSetDepthBounds(
    device: Device,
    commandBuffer: VkCommandBuffer,
    minDepthBounds: c_float,
    maxDepthBounds: c_float,
):
    device.vkCmdSetDepthBounds(
        commandBuffer,
        minDepthBounds,
        maxDepthBounds,
    )

def vkCmdSetStencilCompareMask(
    device: Device,
    commandBuffer: VkCommandBuffer,
    faceMask: c_uint32,
    compareMask: c_uint32,
):
    device.vkCmdSetStencilCompareMask(
        commandBuffer,
        faceMask,
        compareMask,
    )

def vkCmdSetStencilWriteMask(
    device: Device,
    commandBuffer: VkCommandBuffer,
    faceMask: c_uint32,
    writeMask: c_uint32,
):
    device.vkCmdSetStencilWriteMask(
        commandBuffer,
        faceMask,
        writeMask,
    )

def vkCmdSetStencilReference(
    device: Device,
    commandBuffer: VkCommandBuffer,
    faceMask: c_uint32,
    reference: c_uint32,
):
    device.vkCmdSetStencilReference(
        commandBuffer,
        faceMask,
        reference,
    )

def vkCmdBindDescriptorSets(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    layout: VkPipelineLayout,
    firstSet: c_uint32,
    pDescriptorSets: list[VkDescriptorSet],
    pDynamicOffsets: list[c_uint32],
):
    _lens = {len(a) for a in (pDescriptorSets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindDescriptorSets: pDescriptorSets must have the same length')
    descriptorSetCount = _lens.pop() if _lens else 0
    _pDescriptorSets = (VkDescriptorSet * descriptorSetCount)(*pDescriptorSets) if pDescriptorSets is not None else None
    _lens = {len(a) for a in (pDynamicOffsets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindDescriptorSets: pDynamicOffsets must have the same length')
    dynamicOffsetCount = _lens.pop() if _lens else 0
    _pDynamicOffsets = (c_uint32 * dynamicOffsetCount)(*pDynamicOffsets) if pDynamicOffsets is not None else None
    device.vkCmdBindDescriptorSets(commandBuffer, pipelineBindPoint, layout, firstSet, descriptorSetCount, _pDescriptorSets, dynamicOffsetCount, _pDynamicOffsets)

def vkCmdBindIndexBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    indexType: c_int32,
):
    device.vkCmdBindIndexBuffer(
        commandBuffer,
        buffer,
        offset,
        indexType,
    )

def vkCmdBindVertexBuffers(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstBinding: c_uint32,
    pBuffers: list[VkBuffer],
    pOffsets: list[c_uint64],
):
    _lens = {len(a) for a in (pBuffers, pOffsets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindVertexBuffers: pBuffers, pOffsets must have the same length')
    bindingCount = _lens.pop() if _lens else 0
    _pBuffers = (VkBuffer * bindingCount)(*pBuffers) if pBuffers is not None else None
    _pOffsets = (c_uint64 * bindingCount)(*pOffsets) if pOffsets is not None else None
    device.vkCmdBindVertexBuffers(commandBuffer, firstBinding, bindingCount, _pBuffers, _pOffsets)

def vkCmdDraw(
    device: Device,
    commandBuffer: VkCommandBuffer,
    vertexCount: c_uint32,
    instanceCount: c_uint32,
    firstVertex: c_uint32,
    firstInstance: c_uint32,
):
    device.vkCmdDraw(
        commandBuffer,
        vertexCount,
        instanceCount,
        firstVertex,
        firstInstance,
    )

def vkCmdDrawIndexed(
    device: Device,
    commandBuffer: VkCommandBuffer,
    indexCount: c_uint32,
    instanceCount: c_uint32,
    firstIndex: c_uint32,
    vertexOffset: c_int32,
    firstInstance: c_uint32,
):
    device.vkCmdDrawIndexed(
        commandBuffer,
        indexCount,
        instanceCount,
        firstIndex,
        vertexOffset,
        firstInstance,
    )

def vkCmdDrawMultiEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pVertexInfo: list[VkMultiDrawInfoEXT],
    instanceCount: c_uint32,
    firstInstance: c_uint32,
    stride: c_uint32,
):
    _lens = {len(a) for a in (pVertexInfo,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdDrawMultiEXT: pVertexInfo must have the same length')
    drawCount = _lens.pop() if _lens else 0
    _pVertexInfo = (VkMultiDrawInfoEXT * drawCount)(*pVertexInfo) if pVertexInfo is not None else None
    device.vkCmdDrawMultiEXT(commandBuffer, drawCount, _pVertexInfo, instanceCount, firstInstance, stride)

def vkCmdDrawMultiIndexedEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pIndexInfo: list[VkMultiDrawIndexedInfoEXT],
    instanceCount: c_uint32,
    firstInstance: c_uint32,
    stride: c_uint32,
    pVertexOffset: c_int32,
):
    _lens = {len(a) for a in (pIndexInfo,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdDrawMultiIndexedEXT: pIndexInfo must have the same length')
    drawCount = _lens.pop() if _lens else 0
    _pIndexInfo = (VkMultiDrawIndexedInfoEXT * drawCount)(*pIndexInfo) if pIndexInfo is not None else None
    device.vkCmdDrawMultiIndexedEXT(commandBuffer, drawCount, _pIndexInfo, instanceCount, firstInstance, stride, pVertexOffset)

def vkCmdDrawIndirect(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    drawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawIndirect(
        commandBuffer,
        buffer,
        offset,
        drawCount,
        stride,
    )

def vkCmdDrawIndexedIndirect(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    drawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawIndexedIndirect(
        commandBuffer,
        buffer,
        offset,
        drawCount,
        stride,
    )

def vkCmdDispatch(
    device: Device,
    commandBuffer: VkCommandBuffer,
    groupCountX: c_uint32,
    groupCountY: c_uint32,
    groupCountZ: c_uint32,
):
    device.vkCmdDispatch(
        commandBuffer,
        groupCountX,
        groupCountY,
        groupCountZ,
    )

def vkCmdDispatchIndirect(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
):
    device.vkCmdDispatchIndirect(
        commandBuffer,
        buffer,
        offset,
    )

def vkCmdSubpassShadingHUAWEI(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdSubpassShadingHUAWEI(
        commandBuffer,
    )

def vkCmdDrawClusterHUAWEI(
    device: Device,
    commandBuffer: VkCommandBuffer,
    groupCountX: c_uint32,
    groupCountY: c_uint32,
    groupCountZ: c_uint32,
):
    device.vkCmdDrawClusterHUAWEI(
        commandBuffer,
        groupCountX,
        groupCountY,
        groupCountZ,
    )

def vkCmdDrawClusterIndirectHUAWEI(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
):
    device.vkCmdDrawClusterIndirectHUAWEI(
        commandBuffer,
        buffer,
        offset,
    )

def vkCmdUpdatePipelineIndirectBufferNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    pipeline: VkPipeline,
):
    device.vkCmdUpdatePipelineIndirectBufferNV(
        commandBuffer,
        pipelineBindPoint,
        pipeline,
    )

def vkCmdCopyBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcBuffer: VkBuffer,
    dstBuffer: VkBuffer,
    pRegions: list[VkBufferCopy],
):
    _lens = {len(a) for a in (pRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdCopyBuffer: pRegions must have the same length')
    regionCount = _lens.pop() if _lens else 0
    _pRegions = (VkBufferCopy * regionCount)(*pRegions) if pRegions is not None else None
    device.vkCmdCopyBuffer(commandBuffer, srcBuffer, dstBuffer, regionCount, _pRegions)

def vkCmdCopyImage(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcImage: VkImage,
    srcImageLayout: c_int32,
    dstImage: VkImage,
    dstImageLayout: c_int32,
    pRegions: list[VkImageCopy],
):
    _lens = {len(a) for a in (pRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdCopyImage: pRegions must have the same length')
    regionCount = _lens.pop() if _lens else 0
    _pRegions = (VkImageCopy * regionCount)(*pRegions) if pRegions is not None else None
    device.vkCmdCopyImage(commandBuffer, srcImage, srcImageLayout, dstImage, dstImageLayout, regionCount, _pRegions)

def vkCmdBlitImage(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcImage: VkImage,
    srcImageLayout: c_int32,
    dstImage: VkImage,
    dstImageLayout: c_int32,
    pRegions: list[VkImageBlit],
    filter: c_int32,
):
    _lens = {len(a) for a in (pRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBlitImage: pRegions must have the same length')
    regionCount = _lens.pop() if _lens else 0
    _pRegions = (VkImageBlit * regionCount)(*pRegions) if pRegions is not None else None
    device.vkCmdBlitImage(commandBuffer, srcImage, srcImageLayout, dstImage, dstImageLayout, regionCount, _pRegions, filter)

def vkCmdCopyBufferToImage(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcBuffer: VkBuffer,
    dstImage: VkImage,
    dstImageLayout: c_int32,
    pRegions: list[VkBufferImageCopy],
):
    _lens = {len(a) for a in (pRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdCopyBufferToImage: pRegions must have the same length')
    regionCount = _lens.pop() if _lens else 0
    _pRegions = (VkBufferImageCopy * regionCount)(*pRegions) if pRegions is not None else None
    device.vkCmdCopyBufferToImage(commandBuffer, srcBuffer, dstImage, dstImageLayout, regionCount, _pRegions)

def vkCmdCopyImageToBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcImage: VkImage,
    srcImageLayout: c_int32,
    dstBuffer: VkBuffer,
    pRegions: list[VkBufferImageCopy],
):
    _lens = {len(a) for a in (pRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdCopyImageToBuffer: pRegions must have the same length')
    regionCount = _lens.pop() if _lens else 0
    _pRegions = (VkBufferImageCopy * regionCount)(*pRegions) if pRegions is not None else None
    device.vkCmdCopyImageToBuffer(commandBuffer, srcImage, srcImageLayout, dstBuffer, regionCount, _pRegions)

def vkCmdCopyMemoryIndirectNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    copyBufferAddress: c_uint64,
    copyCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdCopyMemoryIndirectNV(
        commandBuffer,
        copyBufferAddress,
        copyCount,
        stride,
    )

def vkCmdCopyMemoryIndirectKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyMemoryIndirectInfo: VkCopyMemoryIndirectInfoKHR,
):
    device.vkCmdCopyMemoryIndirectKHR(
        commandBuffer,
        pCopyMemoryIndirectInfo,
    )

def vkCmdCopyMemoryToImageIndirectNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    copyBufferAddress: c_uint64,
    stride: c_uint32,
    dstImage: VkImage,
    dstImageLayout: c_int32,
    pImageSubresources: list[VkImageSubresourceLayers],
):
    _lens = {len(a) for a in (pImageSubresources,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdCopyMemoryToImageIndirectNV: pImageSubresources must have the same length')
    copyCount = _lens.pop() if _lens else 0
    _pImageSubresources = (VkImageSubresourceLayers * copyCount)(*pImageSubresources) if pImageSubresources is not None else None
    device.vkCmdCopyMemoryToImageIndirectNV(commandBuffer, copyBufferAddress, copyCount, stride, dstImage, dstImageLayout, _pImageSubresources)

def vkCmdCopyMemoryToImageIndirectKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyMemoryToImageIndirectInfo: VkCopyMemoryToImageIndirectInfoKHR,
):
    device.vkCmdCopyMemoryToImageIndirectKHR(
        commandBuffer,
        pCopyMemoryToImageIndirectInfo,
    )

def vkCmdUpdateBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    dstBuffer: VkBuffer,
    dstOffset: c_uint64,
    dataSize: c_uint64,
    pData: c_void_p,
):
    device.vkCmdUpdateBuffer(
        commandBuffer,
        dstBuffer,
        dstOffset,
        dataSize,
        pData,
    )

def vkCmdFillBuffer(
    device: Device,
    commandBuffer: VkCommandBuffer,
    dstBuffer: VkBuffer,
    dstOffset: c_uint64,
    size: c_uint64,
    data: c_uint32,
):
    device.vkCmdFillBuffer(
        commandBuffer,
        dstBuffer,
        dstOffset,
        size,
        data,
    )

def vkCmdClearColorImage(
    device: Device,
    commandBuffer: VkCommandBuffer,
    image: VkImage,
    imageLayout: c_int32,
    pColor: VkClearColorValue,
    pRanges: list[VkImageSubresourceRange],
):
    _lens = {len(a) for a in (pRanges,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdClearColorImage: pRanges must have the same length')
    rangeCount = _lens.pop() if _lens else 0
    _pRanges = (VkImageSubresourceRange * rangeCount)(*pRanges) if pRanges is not None else None
    device.vkCmdClearColorImage(commandBuffer, image, imageLayout, pColor, rangeCount, _pRanges)

def vkCmdClearDepthStencilImage(
    device: Device,
    commandBuffer: VkCommandBuffer,
    image: VkImage,
    imageLayout: c_int32,
    pDepthStencil: VkClearDepthStencilValue,
    pRanges: list[VkImageSubresourceRange],
):
    _lens = {len(a) for a in (pRanges,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdClearDepthStencilImage: pRanges must have the same length')
    rangeCount = _lens.pop() if _lens else 0
    _pRanges = (VkImageSubresourceRange * rangeCount)(*pRanges) if pRanges is not None else None
    device.vkCmdClearDepthStencilImage(commandBuffer, image, imageLayout, pDepthStencil, rangeCount, _pRanges)

def vkCmdClearAttachments(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pAttachments: list[VkClearAttachment],
    pRects: list[VkClearRect],
):
    _lens = {len(a) for a in (pAttachments,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdClearAttachments: pAttachments must have the same length')
    attachmentCount = _lens.pop() if _lens else 0
    _pAttachments = (VkClearAttachment * attachmentCount)(*pAttachments) if pAttachments is not None else None
    _lens = {len(a) for a in (pRects,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdClearAttachments: pRects must have the same length')
    rectCount = _lens.pop() if _lens else 0
    _pRects = (VkClearRect * rectCount)(*pRects) if pRects is not None else None
    device.vkCmdClearAttachments(commandBuffer, attachmentCount, _pAttachments, rectCount, _pRects)

def vkCmdResolveImage(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcImage: VkImage,
    srcImageLayout: c_int32,
    dstImage: VkImage,
    dstImageLayout: c_int32,
    pRegions: list[VkImageResolve],
):
    _lens = {len(a) for a in (pRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdResolveImage: pRegions must have the same length')
    regionCount = _lens.pop() if _lens else 0
    _pRegions = (VkImageResolve * regionCount)(*pRegions) if pRegions is not None else None
    device.vkCmdResolveImage(commandBuffer, srcImage, srcImageLayout, dstImage, dstImageLayout, regionCount, _pRegions)

def vkCmdSetEvent(
    device: Device,
    commandBuffer: VkCommandBuffer,
    event: VkEvent,
    stageMask: c_uint32,
):
    device.vkCmdSetEvent(
        commandBuffer,
        event,
        stageMask,
    )

def vkCmdResetEvent(
    device: Device,
    commandBuffer: VkCommandBuffer,
    event: VkEvent,
    stageMask: c_uint32,
):
    device.vkCmdResetEvent(
        commandBuffer,
        event,
        stageMask,
    )

def vkCmdWaitEvents(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pEvents: list[VkEvent],
    srcStageMask: c_uint32,
    dstStageMask: c_uint32,
    pMemoryBarriers: list[VkMemoryBarrier],
    pBufferMemoryBarriers: list[VkBufferMemoryBarrier],
    pImageMemoryBarriers: list[VkImageMemoryBarrier],
):
    _lens = {len(a) for a in (pEvents,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWaitEvents: pEvents must have the same length')
    eventCount = _lens.pop() if _lens else 0
    _pEvents = (VkEvent * eventCount)(*pEvents) if pEvents is not None else None
    _lens = {len(a) for a in (pMemoryBarriers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWaitEvents: pMemoryBarriers must have the same length')
    memoryBarrierCount = _lens.pop() if _lens else 0
    _pMemoryBarriers = (VkMemoryBarrier * memoryBarrierCount)(*pMemoryBarriers) if pMemoryBarriers is not None else None
    _lens = {len(a) for a in (pBufferMemoryBarriers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWaitEvents: pBufferMemoryBarriers must have the same length')
    bufferMemoryBarrierCount = _lens.pop() if _lens else 0
    _pBufferMemoryBarriers = (VkBufferMemoryBarrier * bufferMemoryBarrierCount)(*pBufferMemoryBarriers) if pBufferMemoryBarriers is not None else None
    _lens = {len(a) for a in (pImageMemoryBarriers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWaitEvents: pImageMemoryBarriers must have the same length')
    imageMemoryBarrierCount = _lens.pop() if _lens else 0
    _pImageMemoryBarriers = (VkImageMemoryBarrier * imageMemoryBarrierCount)(*pImageMemoryBarriers) if pImageMemoryBarriers is not None else None
    device.vkCmdWaitEvents(commandBuffer, eventCount, _pEvents, srcStageMask, dstStageMask, memoryBarrierCount, _pMemoryBarriers, bufferMemoryBarrierCount, _pBufferMemoryBarriers, imageMemoryBarrierCount, _pImageMemoryBarriers)

def vkCmdPipelineBarrier(
    device: Device,
    commandBuffer: VkCommandBuffer,
    srcStageMask: c_uint32,
    dstStageMask: c_uint32,
    dependencyFlags: c_uint32,
    pMemoryBarriers: list[VkMemoryBarrier],
    pBufferMemoryBarriers: list[VkBufferMemoryBarrier],
    pImageMemoryBarriers: list[VkImageMemoryBarrier],
):
    _lens = {len(a) for a in (pMemoryBarriers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdPipelineBarrier: pMemoryBarriers must have the same length')
    memoryBarrierCount = _lens.pop() if _lens else 0
    _pMemoryBarriers = (VkMemoryBarrier * memoryBarrierCount)(*pMemoryBarriers) if pMemoryBarriers is not None else None
    _lens = {len(a) for a in (pBufferMemoryBarriers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdPipelineBarrier: pBufferMemoryBarriers must have the same length')
    bufferMemoryBarrierCount = _lens.pop() if _lens else 0
    _pBufferMemoryBarriers = (VkBufferMemoryBarrier * bufferMemoryBarrierCount)(*pBufferMemoryBarriers) if pBufferMemoryBarriers is not None else None
    _lens = {len(a) for a in (pImageMemoryBarriers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdPipelineBarrier: pImageMemoryBarriers must have the same length')
    imageMemoryBarrierCount = _lens.pop() if _lens else 0
    _pImageMemoryBarriers = (VkImageMemoryBarrier * imageMemoryBarrierCount)(*pImageMemoryBarriers) if pImageMemoryBarriers is not None else None
    device.vkCmdPipelineBarrier(commandBuffer, srcStageMask, dstStageMask, dependencyFlags, memoryBarrierCount, _pMemoryBarriers, bufferMemoryBarrierCount, _pBufferMemoryBarriers, imageMemoryBarrierCount, _pImageMemoryBarriers)

def vkCmdBeginQuery(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    query: c_uint32,
    flags: c_uint32,
):
    device.vkCmdBeginQuery(
        commandBuffer,
        queryPool,
        query,
        flags,
    )

def vkCmdEndQuery(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    query: c_uint32,
):
    device.vkCmdEndQuery(
        commandBuffer,
        queryPool,
        query,
    )

def vkCmdBeginConditionalRenderingEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pConditionalRenderingBegin: VkConditionalRenderingBeginInfoEXT,
):
    device.vkCmdBeginConditionalRenderingEXT(
        commandBuffer,
        pConditionalRenderingBegin,
    )

def vkCmdEndConditionalRenderingEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdEndConditionalRenderingEXT(
        commandBuffer,
    )

def vkCmdBeginCustomResolveEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBeginCustomResolveInfo: VkBeginCustomResolveInfoEXT,
):
    device.vkCmdBeginCustomResolveEXT(
        commandBuffer,
        pBeginCustomResolveInfo,
    )

def vkCmdResetQueryPool(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
    queryCount: c_uint32,
):
    device.vkCmdResetQueryPool(
        commandBuffer,
        queryPool,
        firstQuery,
        queryCount,
    )

def vkCmdWriteTimestamp(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineStage: c_int32,
    queryPool: VkQueryPool,
    query: c_uint32,
):
    device.vkCmdWriteTimestamp(
        commandBuffer,
        pipelineStage,
        queryPool,
        query,
    )

def vkCmdCopyQueryPoolResults(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
    queryCount: c_uint32,
    dstBuffer: VkBuffer,
    dstOffset: c_uint64,
    stride: c_uint64,
    flags: c_uint32,
):
    device.vkCmdCopyQueryPoolResults(
        commandBuffer,
        queryPool,
        firstQuery,
        queryCount,
        dstBuffer,
        dstOffset,
        stride,
        flags,
    )

def vkCmdPushConstants(
    device: Device,
    commandBuffer: VkCommandBuffer,
    layout: VkPipelineLayout,
    stageFlags: c_uint32,
    offset: c_uint32,
    size: c_uint32,
    pValues: c_void_p,
):
    device.vkCmdPushConstants(
        commandBuffer,
        layout,
        stageFlags,
        offset,
        size,
        pValues,
    )

def vkCmdBeginRenderPass(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRenderPassBegin: VkRenderPassBeginInfo,
    contents: c_int32,
):
    device.vkCmdBeginRenderPass(
        commandBuffer,
        pRenderPassBegin,
        contents,
    )

def vkCmdNextSubpass(
    device: Device,
    commandBuffer: VkCommandBuffer,
    contents: c_int32,
):
    device.vkCmdNextSubpass(
        commandBuffer,
        contents,
    )

def vkCmdEndRenderPass(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdEndRenderPass(
        commandBuffer,
    )

def vkCmdExecuteCommands(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCommandBuffers: list[VkCommandBuffer],
):
    _lens = {len(a) for a in (pCommandBuffers,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdExecuteCommands: pCommandBuffers must have the same length')
    commandBufferCount = _lens.pop() if _lens else 0
    _pCommandBuffers = (VkCommandBuffer * commandBufferCount)(*pCommandBuffers) if pCommandBuffers is not None else None
    device.vkCmdExecuteCommands(commandBuffer, commandBufferCount, _pCommandBuffers)

def vkCreateAndroidSurfaceKHR(
    instance: Instance,
    pCreateInfo: VkAndroidSurfaceCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateAndroidSurfaceKHR(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateAndroidSurfaceKHR'
    )
    return pSurface

def vkCreateSurfaceOHOS(
    instance: Instance,
    pCreateInfo: VkSurfaceCreateInfoOHOS,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateSurfaceOHOS(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateSurfaceOHOS'
    )
    return pSurface

def vkGetPhysicalDeviceDisplayPropertiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceDisplayPropertiesKHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceDisplayPropertiesKHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayPropertiesKHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceDisplayPropertiesKHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceDisplayPropertiesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceDisplayPlanePropertiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceDisplayPlanePropertiesKHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceDisplayPlanePropertiesKHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayPlanePropertiesKHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceDisplayPlanePropertiesKHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceDisplayPlanePropertiesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDisplayPlaneSupportedDisplaysKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    planeIndex: c_uint32,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetDisplayPlaneSupportedDisplaysKHR(physicalDevice, planeIndex, _count, None), (0, 5), 'vkGetDisplayPlaneSupportedDisplaysKHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayKHR * _count.value)()
        if check(instance.vkGetDisplayPlaneSupportedDisplaysKHR(physicalDevice, planeIndex, _count, _items), (0, 5), 'vkGetDisplayPlaneSupportedDisplaysKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDisplayModePropertiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    display: VkDisplayKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetDisplayModePropertiesKHR(physicalDevice, display, _count, None), (0, 5), 'vkGetDisplayModePropertiesKHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayModePropertiesKHR * _count.value)()
        if check(instance.vkGetDisplayModePropertiesKHR(physicalDevice, display, _count, _items), (0, 5), 'vkGetDisplayModePropertiesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateDisplayModeKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    display: VkDisplayKHR,
    pCreateInfo: VkDisplayModeCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkDisplayModeKHR:
    pMode = VkDisplayModeKHR()
    check(
        instance.vkCreateDisplayModeKHR(
            physicalDevice,
            display,
            pCreateInfo,
            pAllocator,
            pMode,
        ), (0,), 'vkCreateDisplayModeKHR'
    )
    return pMode

def vkGetDisplayPlaneCapabilitiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    mode: VkDisplayModeKHR,
    planeIndex: c_uint32,
) -> object:
    _pCapabilities = VkDisplayPlaneCapabilitiesKHR()
    _res = check(instance.vkGetDisplayPlaneCapabilitiesKHR(physicalDevice, mode, planeIndex, _pCapabilities), (0,), 'vkGetDisplayPlaneCapabilitiesKHR')
    return _pCapabilities

def vkCreateDisplayPlaneSurfaceKHR(
    instance: Instance,
    pCreateInfo: VkDisplaySurfaceCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateDisplayPlaneSurfaceKHR(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateDisplayPlaneSurfaceKHR'
    )
    return pSurface

def vkCreateSharedSwapchainsKHR(
    device: Device,
    pCreateInfos: list[VkSwapchainCreateInfoKHR],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateSharedSwapchainsKHR: pCreateInfos must have the same length')
    swapchainCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkSwapchainCreateInfoKHR * swapchainCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pSwapchains = (VkSwapchainKHR * swapchainCount)()
    check(device.vkCreateSharedSwapchainsKHR(swapchainCount, _pCreateInfos, pAllocator, _pSwapchains), (0,), 'vkCreateSharedSwapchainsKHR')
    return list(_pSwapchains)

def vkDestroySurfaceKHR(
    instance: Instance,
    surface: VkSurfaceKHR,
    pAllocator: VkAllocationCallbacks,
):
    instance.vkDestroySurfaceKHR(
        surface,
        pAllocator,
    )

def vkGetPhysicalDeviceSurfaceSupportKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    surface: VkSurfaceKHR,
) -> object:
    _pSupported = c_uint32()
    _res = check(instance.vkGetPhysicalDeviceSurfaceSupportKHR(physicalDevice, queueFamilyIndex, surface, _pSupported), (0,), 'vkGetPhysicalDeviceSurfaceSupportKHR')
    return _pSupported.value

def vkGetPhysicalDeviceSurfaceCapabilitiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    surface: VkSurfaceKHR,
) -> object:
    _pSurfaceCapabilities = VkSurfaceCapabilitiesKHR()
    _res = check(instance.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(physicalDevice, surface, _pSurfaceCapabilities), (0,), 'vkGetPhysicalDeviceSurfaceCapabilitiesKHR')
    return _pSurfaceCapabilities

def vkGetPhysicalDeviceSurfaceFormatsKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    surface: VkSurfaceKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceSurfaceFormatsKHR(physicalDevice, surface, _count, None), (0, 5), 'vkGetPhysicalDeviceSurfaceFormatsKHR')
        if _count.value == 0:
            return []
        _items = (VkSurfaceFormatKHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceSurfaceFormatsKHR(physicalDevice, surface, _count, _items), (0, 5), 'vkGetPhysicalDeviceSurfaceFormatsKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceSurfacePresentModesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    surface: VkSurfaceKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceSurfacePresentModesKHR(physicalDevice, surface, _count, None), (0, 5), 'vkGetPhysicalDeviceSurfacePresentModesKHR')
        if _count.value == 0:
            return []
        _items = (c_int32 * _count.value)()
        if check(instance.vkGetPhysicalDeviceSurfacePresentModesKHR(physicalDevice, surface, _count, _items), (0, 5), 'vkGetPhysicalDeviceSurfacePresentModesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateSwapchainKHR(
    device: Device,
    pCreateInfo: VkSwapchainCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSwapchainKHR:
    pSwapchain = VkSwapchainKHR()
    check(
        device.vkCreateSwapchainKHR(
            pCreateInfo,
            pAllocator,
            pSwapchain,
        ), (0,), 'vkCreateSwapchainKHR'
    )
    return pSwapchain

def vkDestroySwapchainKHR(
    device: Device,
    swapchain: VkSwapchainKHR,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroySwapchainKHR(
        swapchain,
        pAllocator,
    )

def vkGetSwapchainImagesKHR(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetSwapchainImagesKHR(swapchain, _count, None), (0, 5), 'vkGetSwapchainImagesKHR')
        if _count.value == 0:
            return []
        _items = (VkImage * _count.value)()
        if check(device.vkGetSwapchainImagesKHR(swapchain, _count, _items), (0, 5), 'vkGetSwapchainImagesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkAcquireNextImageKHR(
    device: Device,
    swapchain: VkSwapchainKHR,
    timeout: c_uint64,
    semaphore: VkSemaphore,
    fence: VkFence,
) -> object:
    _pImageIndex = c_uint32()
    _res = check(device.vkAcquireNextImageKHR(swapchain, timeout, semaphore, fence, _pImageIndex), (0, 2, 1, 1000001003), 'vkAcquireNextImageKHR')
    return (_pImageIndex.value, _res)

def vkQueuePresentKHR(
    device: Device,
    queue: VkQueue,
    pPresentInfo: VkPresentInfoKHR,
) -> int:
    return check(
        device.vkQueuePresentKHR(
            queue,
            pPresentInfo,
        ), (0, 1000001003), 'vkQueuePresentKHR'
    )

def vkCreateViSurfaceNN(
    instance: Instance,
    pCreateInfo: VkViSurfaceCreateInfoNN,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateViSurfaceNN(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateViSurfaceNN'
    )
    return pSurface

def vkCreateWaylandSurfaceKHR(
    instance: Instance,
    pCreateInfo: VkWaylandSurfaceCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateWaylandSurfaceKHR(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateWaylandSurfaceKHR'
    )
    return pSurface

def vkGetPhysicalDeviceWaylandPresentationSupportKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    display: object,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceWaylandPresentationSupportKHR(
        physicalDevice,
        queueFamilyIndex,
        display,
    )

def vkCreateUbmSurfaceSEC(
    instance: Instance,
    pCreateInfo: VkUbmSurfaceCreateInfoSEC,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateUbmSurfaceSEC(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateUbmSurfaceSEC'
    )
    return pSurface

def vkGetPhysicalDeviceUbmPresentationSupportSEC(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    device: object,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceUbmPresentationSupportSEC(
        physicalDevice,
        queueFamilyIndex,
        device,
    )

def vkCreateWin32SurfaceKHR(
    instance: Instance,
    pCreateInfo: VkWin32SurfaceCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateWin32SurfaceKHR(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateWin32SurfaceKHR'
    )
    return pSurface

def vkGetPhysicalDeviceWin32PresentationSupportKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceWin32PresentationSupportKHR(
        physicalDevice,
        queueFamilyIndex,
    )

def vkCreateXlibSurfaceKHR(
    instance: Instance,
    pCreateInfo: VkXlibSurfaceCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateXlibSurfaceKHR(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateXlibSurfaceKHR'
    )
    return pSurface

def vkGetPhysicalDeviceXlibPresentationSupportKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    dpy: object,
    visualID: c_uint32,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceXlibPresentationSupportKHR(
        physicalDevice,
        queueFamilyIndex,
        dpy,
        visualID,
    )

def vkCreateXcbSurfaceKHR(
    instance: Instance,
    pCreateInfo: VkXcbSurfaceCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateXcbSurfaceKHR(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateXcbSurfaceKHR'
    )
    return pSurface

def vkGetPhysicalDeviceXcbPresentationSupportKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    connection: object,
    visual_id: c_uint32,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceXcbPresentationSupportKHR(
        physicalDevice,
        queueFamilyIndex,
        connection,
        visual_id,
    )

def vkCreateDirectFBSurfaceEXT(
    instance: Instance,
    pCreateInfo: VkDirectFBSurfaceCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateDirectFBSurfaceEXT(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateDirectFBSurfaceEXT'
    )
    return pSurface

def vkGetPhysicalDeviceDirectFBPresentationSupportEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    dfb: object,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceDirectFBPresentationSupportEXT(
        physicalDevice,
        queueFamilyIndex,
        dfb,
    )

def vkCreateImagePipeSurfaceFUCHSIA(
    instance: Instance,
    pCreateInfo: VkImagePipeSurfaceCreateInfoFUCHSIA,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateImagePipeSurfaceFUCHSIA(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateImagePipeSurfaceFUCHSIA'
    )
    return pSurface

def vkCreateStreamDescriptorSurfaceGGP(
    instance: Instance,
    pCreateInfo: VkStreamDescriptorSurfaceCreateInfoGGP,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateStreamDescriptorSurfaceGGP(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateStreamDescriptorSurfaceGGP'
    )
    return pSurface

def vkCreateScreenSurfaceQNX(
    instance: Instance,
    pCreateInfo: VkScreenSurfaceCreateInfoQNX,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateScreenSurfaceQNX(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateScreenSurfaceQNX'
    )
    return pSurface

def vkGetPhysicalDeviceScreenPresentationSupportQNX(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    window: object,
) -> c_uint32:
    return instance.vkGetPhysicalDeviceScreenPresentationSupportQNX(
        physicalDevice,
        queueFamilyIndex,
        window,
    )

def vkCreateDebugReportCallbackEXT(
    instance: Instance,
    pCreateInfo: VkDebugReportCallbackCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkDebugReportCallbackEXT:
    pCallback = VkDebugReportCallbackEXT()
    check(
        instance.vkCreateDebugReportCallbackEXT(
            pCreateInfo,
            pAllocator,
            pCallback,
        ), (0,), 'vkCreateDebugReportCallbackEXT'
    )
    return pCallback

def vkDestroyDebugReportCallbackEXT(
    instance: Instance,
    callback: VkDebugReportCallbackEXT,
    pAllocator: VkAllocationCallbacks,
):
    instance.vkDestroyDebugReportCallbackEXT(
        callback,
        pAllocator,
    )

def vkDebugReportMessageEXT(
    instance: Instance,
    flags: c_uint32,
    objectType: c_int32,
    object: c_uint64,
    location: c_size_t,
    messageCode: c_int32,
    pLayerPrefix: c_char_p,
    pMessage: c_char_p,
):
    instance.vkDebugReportMessageEXT(
        flags,
        objectType,
        object,
        location,
        messageCode,
        pLayerPrefix,
        pMessage,
    )

def vkDebugMarkerSetObjectNameEXT(
    device: Device,
    pNameInfo: VkDebugMarkerObjectNameInfoEXT,
) -> int:
    return check(
        device.vkDebugMarkerSetObjectNameEXT(
            pNameInfo,
        ), (0,), 'vkDebugMarkerSetObjectNameEXT'
    )

def vkDebugMarkerSetObjectTagEXT(
    device: Device,
    pTagInfo: VkDebugMarkerObjectTagInfoEXT,
) -> int:
    return check(
        device.vkDebugMarkerSetObjectTagEXT(
            pTagInfo,
        ), (0,), 'vkDebugMarkerSetObjectTagEXT'
    )

def vkCmdDebugMarkerBeginEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pMarkerInfo: VkDebugMarkerMarkerInfoEXT,
):
    device.vkCmdDebugMarkerBeginEXT(
        commandBuffer,
        pMarkerInfo,
    )

def vkCmdDebugMarkerEndEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdDebugMarkerEndEXT(
        commandBuffer,
    )

def vkCmdDebugMarkerInsertEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pMarkerInfo: VkDebugMarkerMarkerInfoEXT,
):
    device.vkCmdDebugMarkerInsertEXT(
        commandBuffer,
        pMarkerInfo,
    )

def vkGetPhysicalDeviceExternalImageFormatPropertiesNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    format: c_int32,
    type: c_int32,
    tiling: c_int32,
    usage: c_uint32,
    flags: c_uint32,
    externalHandleType: c_uint32,
) -> object:
    _pExternalImageFormatProperties = VkExternalImageFormatPropertiesNV()
    _res = check(instance.vkGetPhysicalDeviceExternalImageFormatPropertiesNV(physicalDevice, format, type, tiling, usage, flags, externalHandleType, _pExternalImageFormatProperties), (0,), 'vkGetPhysicalDeviceExternalImageFormatPropertiesNV')
    return _pExternalImageFormatProperties

def vkGetMemoryWin32HandleNV(
    device: Device,
    memory: VkDeviceMemory,
    handleType: c_uint32,
) -> object:
    _pHandle = c_void_p()
    _res = check(device.vkGetMemoryWin32HandleNV(memory, handleType, _pHandle), (0,), 'vkGetMemoryWin32HandleNV')
    return _pHandle.value

def vkCmdExecuteGeneratedCommandsNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    isPreprocessed: c_uint32,
    pGeneratedCommandsInfo: VkGeneratedCommandsInfoNV,
):
    device.vkCmdExecuteGeneratedCommandsNV(
        commandBuffer,
        isPreprocessed,
        pGeneratedCommandsInfo,
    )

def vkCmdPreprocessGeneratedCommandsNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pGeneratedCommandsInfo: VkGeneratedCommandsInfoNV,
):
    device.vkCmdPreprocessGeneratedCommandsNV(
        commandBuffer,
        pGeneratedCommandsInfo,
    )

def vkCmdBindPipelineShaderGroupNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    pipeline: VkPipeline,
    groupIndex: c_uint32,
):
    device.vkCmdBindPipelineShaderGroupNV(
        commandBuffer,
        pipelineBindPoint,
        pipeline,
        groupIndex,
    )

def vkGetGeneratedCommandsMemoryRequirementsNV(
    device: Device,
    pInfo: VkGeneratedCommandsMemoryRequirementsInfoNV,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetGeneratedCommandsMemoryRequirementsNV(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkCreateIndirectCommandsLayoutNV(
    device: Device,
    pCreateInfo: VkIndirectCommandsLayoutCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkIndirectCommandsLayoutNV:
    pIndirectCommandsLayout = VkIndirectCommandsLayoutNV()
    check(
        device.vkCreateIndirectCommandsLayoutNV(
            pCreateInfo,
            pAllocator,
            pIndirectCommandsLayout,
        ), (0,), 'vkCreateIndirectCommandsLayoutNV'
    )
    return pIndirectCommandsLayout

def vkDestroyIndirectCommandsLayoutNV(
    device: Device,
    indirectCommandsLayout: VkIndirectCommandsLayoutNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyIndirectCommandsLayoutNV(
        indirectCommandsLayout,
        pAllocator,
    )

def vkCmdExecuteGeneratedCommandsEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    isPreprocessed: c_uint32,
    pGeneratedCommandsInfo: VkGeneratedCommandsInfoEXT,
):
    device.vkCmdExecuteGeneratedCommandsEXT(
        commandBuffer,
        isPreprocessed,
        pGeneratedCommandsInfo,
    )

def vkCmdPreprocessGeneratedCommandsEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pGeneratedCommandsInfo: VkGeneratedCommandsInfoEXT,
    stateCommandBuffer: VkCommandBuffer,
):
    device.vkCmdPreprocessGeneratedCommandsEXT(
        commandBuffer,
        pGeneratedCommandsInfo,
        stateCommandBuffer,
    )

def vkGetGeneratedCommandsMemoryRequirementsEXT(
    device: Device,
    pInfo: VkGeneratedCommandsMemoryRequirementsInfoEXT,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetGeneratedCommandsMemoryRequirementsEXT(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkCreateIndirectCommandsLayoutEXT(
    device: Device,
    pCreateInfo: VkIndirectCommandsLayoutCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkIndirectCommandsLayoutEXT:
    pIndirectCommandsLayout = VkIndirectCommandsLayoutEXT()
    check(
        device.vkCreateIndirectCommandsLayoutEXT(
            pCreateInfo,
            pAllocator,
            pIndirectCommandsLayout,
        ), (0,), 'vkCreateIndirectCommandsLayoutEXT'
    )
    return pIndirectCommandsLayout

def vkDestroyIndirectCommandsLayoutEXT(
    device: Device,
    indirectCommandsLayout: VkIndirectCommandsLayoutEXT,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyIndirectCommandsLayoutEXT(
        indirectCommandsLayout,
        pAllocator,
    )

def vkCreateIndirectExecutionSetEXT(
    device: Device,
    pCreateInfo: VkIndirectExecutionSetCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkIndirectExecutionSetEXT:
    pIndirectExecutionSet = VkIndirectExecutionSetEXT()
    check(
        device.vkCreateIndirectExecutionSetEXT(
            pCreateInfo,
            pAllocator,
            pIndirectExecutionSet,
        ), (0,), 'vkCreateIndirectExecutionSetEXT'
    )
    return pIndirectExecutionSet

def vkDestroyIndirectExecutionSetEXT(
    device: Device,
    indirectExecutionSet: VkIndirectExecutionSetEXT,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyIndirectExecutionSetEXT(
        indirectExecutionSet,
        pAllocator,
    )

def vkUpdateIndirectExecutionSetPipelineEXT(
    device: Device,
    indirectExecutionSet: VkIndirectExecutionSetEXT,
    pExecutionSetWrites: list[VkWriteIndirectExecutionSetPipelineEXT],
):
    _lens = {len(a) for a in (pExecutionSetWrites,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkUpdateIndirectExecutionSetPipelineEXT: pExecutionSetWrites must have the same length')
    executionSetWriteCount = _lens.pop() if _lens else 0
    _pExecutionSetWrites = (VkWriteIndirectExecutionSetPipelineEXT * executionSetWriteCount)(*pExecutionSetWrites) if pExecutionSetWrites is not None else None
    device.vkUpdateIndirectExecutionSetPipelineEXT(indirectExecutionSet, executionSetWriteCount, _pExecutionSetWrites)

def vkUpdateIndirectExecutionSetShaderEXT(
    device: Device,
    indirectExecutionSet: VkIndirectExecutionSetEXT,
    pExecutionSetWrites: list[VkWriteIndirectExecutionSetShaderEXT],
):
    _lens = {len(a) for a in (pExecutionSetWrites,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkUpdateIndirectExecutionSetShaderEXT: pExecutionSetWrites must have the same length')
    executionSetWriteCount = _lens.pop() if _lens else 0
    _pExecutionSetWrites = (VkWriteIndirectExecutionSetShaderEXT * executionSetWriteCount)(*pExecutionSetWrites) if pExecutionSetWrites is not None else None
    device.vkUpdateIndirectExecutionSetShaderEXT(indirectExecutionSet, executionSetWriteCount, _pExecutionSetWrites)

def vkGetPhysicalDeviceFeatures2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> object:
    _pFeatures = VkPhysicalDeviceFeatures2()
    instance.vkGetPhysicalDeviceFeatures2(physicalDevice, _pFeatures)
    return _pFeatures

def vkGetPhysicalDeviceProperties2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> object:
    _pProperties = VkPhysicalDeviceProperties2()
    instance.vkGetPhysicalDeviceProperties2(physicalDevice, _pProperties)
    return _pProperties

def vkGetPhysicalDeviceFormatProperties2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    format: c_int32,
) -> object:
    _pFormatProperties = VkFormatProperties2()
    instance.vkGetPhysicalDeviceFormatProperties2(physicalDevice, format, _pFormatProperties)
    return _pFormatProperties

def vkGetPhysicalDeviceImageFormatProperties2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pImageFormatInfo: VkPhysicalDeviceImageFormatInfo2,
) -> object:
    _pImageFormatProperties = VkImageFormatProperties2()
    _res = check(instance.vkGetPhysicalDeviceImageFormatProperties2(physicalDevice, pImageFormatInfo, _pImageFormatProperties), (0,), 'vkGetPhysicalDeviceImageFormatProperties2')
    return _pImageFormatProperties

def vkGetPhysicalDeviceQueueFamilyProperties2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    instance.vkGetPhysicalDeviceQueueFamilyProperties2(physicalDevice, _count, None)
    if _count.value == 0:
        return []
    _items = (VkQueueFamilyProperties2 * _count.value)()
    instance.vkGetPhysicalDeviceQueueFamilyProperties2(physicalDevice, _count, _items)
    return list(_items)[:_count.value]

def vkGetPhysicalDeviceMemoryProperties2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> object:
    _pMemoryProperties = VkPhysicalDeviceMemoryProperties2()
    instance.vkGetPhysicalDeviceMemoryProperties2(physicalDevice, _pMemoryProperties)
    return _pMemoryProperties

def vkGetPhysicalDeviceSparseImageFormatProperties2(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pFormatInfo: VkPhysicalDeviceSparseImageFormatInfo2,
) -> list:
    _count = c_uint32(0)
    instance.vkGetPhysicalDeviceSparseImageFormatProperties2(physicalDevice, pFormatInfo, _count, None)
    if _count.value == 0:
        return []
    _items = (VkSparseImageFormatProperties2 * _count.value)()
    instance.vkGetPhysicalDeviceSparseImageFormatProperties2(physicalDevice, pFormatInfo, _count, _items)
    return list(_items)[:_count.value]

def vkCmdPushDescriptorSet(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    layout: VkPipelineLayout,
    set: c_uint32,
    pDescriptorWrites: list[VkWriteDescriptorSet],
):
    _lens = {len(a) for a in (pDescriptorWrites,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdPushDescriptorSet: pDescriptorWrites must have the same length')
    descriptorWriteCount = _lens.pop() if _lens else 0
    _pDescriptorWrites = (VkWriteDescriptorSet * descriptorWriteCount)(*pDescriptorWrites) if pDescriptorWrites is not None else None
    device.vkCmdPushDescriptorSet(commandBuffer, pipelineBindPoint, layout, set, descriptorWriteCount, _pDescriptorWrites)

def vkTrimCommandPool(
    device: Device,
    commandPool: VkCommandPool,
    flags: c_uint32,
):
    device.vkTrimCommandPool(
        commandPool,
        flags,
    )

def vkGetPhysicalDeviceExternalBufferProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pExternalBufferInfo: VkPhysicalDeviceExternalBufferInfo,
) -> object:
    _pExternalBufferProperties = VkExternalBufferProperties()
    instance.vkGetPhysicalDeviceExternalBufferProperties(physicalDevice, pExternalBufferInfo, _pExternalBufferProperties)
    return _pExternalBufferProperties

def vkGetMemoryWin32HandleKHR(
    device: Device,
    pGetWin32HandleInfo: VkMemoryGetWin32HandleInfoKHR,
) -> object:
    _pHandle = c_void_p()
    _res = check(device.vkGetMemoryWin32HandleKHR(pGetWin32HandleInfo, _pHandle), (0,), 'vkGetMemoryWin32HandleKHR')
    return _pHandle.value

def vkGetMemoryWin32HandlePropertiesKHR(
    device: Device,
    handleType: c_int32,
    handle: c_void_p,
) -> object:
    _pMemoryWin32HandleProperties = VkMemoryWin32HandlePropertiesKHR()
    _res = check(device.vkGetMemoryWin32HandlePropertiesKHR(handleType, handle, _pMemoryWin32HandleProperties), (0,), 'vkGetMemoryWin32HandlePropertiesKHR')
    return _pMemoryWin32HandleProperties

def vkGetMemoryFdKHR(
    device: Device,
    pGetFdInfo: VkMemoryGetFdInfoKHR,
) -> object:
    _pFd = c_int()
    _res = check(device.vkGetMemoryFdKHR(pGetFdInfo, _pFd), (0,), 'vkGetMemoryFdKHR')
    return _pFd.value

def vkGetMemoryFdPropertiesKHR(
    device: Device,
    handleType: c_int32,
    fd: c_int,
) -> object:
    _pMemoryFdProperties = VkMemoryFdPropertiesKHR()
    _res = check(device.vkGetMemoryFdPropertiesKHR(handleType, fd, _pMemoryFdProperties), (0,), 'vkGetMemoryFdPropertiesKHR')
    return _pMemoryFdProperties

def vkGetMemoryZirconHandleFUCHSIA(
    device: Device,
    pGetZirconHandleInfo: VkMemoryGetZirconHandleInfoFUCHSIA,
) -> object:
    _pZirconHandle = c_uint32()
    _res = check(device.vkGetMemoryZirconHandleFUCHSIA(pGetZirconHandleInfo, _pZirconHandle), (0,), 'vkGetMemoryZirconHandleFUCHSIA')
    return _pZirconHandle.value

def vkGetMemoryZirconHandlePropertiesFUCHSIA(
    device: Device,
    handleType: c_int32,
    zirconHandle: c_uint32,
) -> object:
    _pMemoryZirconHandleProperties = VkMemoryZirconHandlePropertiesFUCHSIA()
    _res = check(device.vkGetMemoryZirconHandlePropertiesFUCHSIA(handleType, zirconHandle, _pMemoryZirconHandleProperties), (0,), 'vkGetMemoryZirconHandlePropertiesFUCHSIA')
    return _pMemoryZirconHandleProperties

def vkGetMemoryRemoteAddressNV(
    device: Device,
    pMemoryGetRemoteAddressInfo: VkMemoryGetRemoteAddressInfoNV,
    pAddress: object,
) -> int:
    return check(
        device.vkGetMemoryRemoteAddressNV(
            pMemoryGetRemoteAddressInfo,
            pAddress,
        ), (0,), 'vkGetMemoryRemoteAddressNV'
    )

def vkGetMemorySciBufNV(
    device: Device,
    pGetSciBufInfo: VkMemoryGetSciBufInfoNV,
) -> object:
    _pHandle = c_void_p()
    _res = check(device.vkGetMemorySciBufNV(pGetSciBufInfo, _pHandle), (0,), 'vkGetMemorySciBufNV')
    return _pHandle.value

def vkGetPhysicalDeviceExternalMemorySciBufPropertiesNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    handleType: c_int32,
    handle: c_void_p,
) -> object:
    _pMemorySciBufProperties = VkMemorySciBufPropertiesNV()
    _res = check(instance.vkGetPhysicalDeviceExternalMemorySciBufPropertiesNV(physicalDevice, handleType, handle, _pMemorySciBufProperties), (0,), 'vkGetPhysicalDeviceExternalMemorySciBufPropertiesNV')
    return _pMemorySciBufProperties

def vkGetPhysicalDeviceSciBufAttributesNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pAttributes: c_void_p,
) -> int:
    return check(
        instance.vkGetPhysicalDeviceSciBufAttributesNV(
            physicalDevice,
            pAttributes,
        ), (0,), 'vkGetPhysicalDeviceSciBufAttributesNV'
    )

def vkGetPhysicalDeviceExternalSemaphoreProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pExternalSemaphoreInfo: VkPhysicalDeviceExternalSemaphoreInfo,
) -> object:
    _pExternalSemaphoreProperties = VkExternalSemaphoreProperties()
    instance.vkGetPhysicalDeviceExternalSemaphoreProperties(physicalDevice, pExternalSemaphoreInfo, _pExternalSemaphoreProperties)
    return _pExternalSemaphoreProperties

def vkGetSemaphoreWin32HandleKHR(
    device: Device,
    pGetWin32HandleInfo: VkSemaphoreGetWin32HandleInfoKHR,
) -> object:
    _pHandle = c_void_p()
    _res = check(device.vkGetSemaphoreWin32HandleKHR(pGetWin32HandleInfo, _pHandle), (0,), 'vkGetSemaphoreWin32HandleKHR')
    return _pHandle.value

def vkImportSemaphoreWin32HandleKHR(
    device: Device,
    pImportSemaphoreWin32HandleInfo: VkImportSemaphoreWin32HandleInfoKHR,
) -> int:
    return check(
        device.vkImportSemaphoreWin32HandleKHR(
            pImportSemaphoreWin32HandleInfo,
        ), (0,), 'vkImportSemaphoreWin32HandleKHR'
    )

def vkGetSemaphoreFdKHR(
    device: Device,
    pGetFdInfo: VkSemaphoreGetFdInfoKHR,
) -> object:
    _pFd = c_int()
    _res = check(device.vkGetSemaphoreFdKHR(pGetFdInfo, _pFd), (0,), 'vkGetSemaphoreFdKHR')
    return _pFd.value

def vkImportSemaphoreFdKHR(
    device: Device,
    pImportSemaphoreFdInfo: VkImportSemaphoreFdInfoKHR,
) -> int:
    return check(
        device.vkImportSemaphoreFdKHR(
            pImportSemaphoreFdInfo,
        ), (0,), 'vkImportSemaphoreFdKHR'
    )

def vkGetSemaphoreZirconHandleFUCHSIA(
    device: Device,
    pGetZirconHandleInfo: VkSemaphoreGetZirconHandleInfoFUCHSIA,
) -> object:
    _pZirconHandle = c_uint32()
    _res = check(device.vkGetSemaphoreZirconHandleFUCHSIA(pGetZirconHandleInfo, _pZirconHandle), (0,), 'vkGetSemaphoreZirconHandleFUCHSIA')
    return _pZirconHandle.value

def vkImportSemaphoreZirconHandleFUCHSIA(
    device: Device,
    pImportSemaphoreZirconHandleInfo: VkImportSemaphoreZirconHandleInfoFUCHSIA,
) -> int:
    return check(
        device.vkImportSemaphoreZirconHandleFUCHSIA(
            pImportSemaphoreZirconHandleInfo,
        ), (0,), 'vkImportSemaphoreZirconHandleFUCHSIA'
    )

def vkGetPhysicalDeviceExternalFenceProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pExternalFenceInfo: VkPhysicalDeviceExternalFenceInfo,
) -> object:
    _pExternalFenceProperties = VkExternalFenceProperties()
    instance.vkGetPhysicalDeviceExternalFenceProperties(physicalDevice, pExternalFenceInfo, _pExternalFenceProperties)
    return _pExternalFenceProperties

def vkGetFenceWin32HandleKHR(
    device: Device,
    pGetWin32HandleInfo: VkFenceGetWin32HandleInfoKHR,
) -> object:
    _pHandle = c_void_p()
    _res = check(device.vkGetFenceWin32HandleKHR(pGetWin32HandleInfo, _pHandle), (0,), 'vkGetFenceWin32HandleKHR')
    return _pHandle.value

def vkImportFenceWin32HandleKHR(
    device: Device,
    pImportFenceWin32HandleInfo: VkImportFenceWin32HandleInfoKHR,
) -> int:
    return check(
        device.vkImportFenceWin32HandleKHR(
            pImportFenceWin32HandleInfo,
        ), (0,), 'vkImportFenceWin32HandleKHR'
    )

def vkGetFenceFdKHR(
    device: Device,
    pGetFdInfo: VkFenceGetFdInfoKHR,
) -> object:
    _pFd = c_int()
    _res = check(device.vkGetFenceFdKHR(pGetFdInfo, _pFd), (0,), 'vkGetFenceFdKHR')
    return _pFd.value

def vkImportFenceFdKHR(
    device: Device,
    pImportFenceFdInfo: VkImportFenceFdInfoKHR,
) -> int:
    return check(
        device.vkImportFenceFdKHR(
            pImportFenceFdInfo,
        ), (0,), 'vkImportFenceFdKHR'
    )

def vkGetFenceSciSyncFenceNV(
    device: Device,
    pGetSciSyncHandleInfo: VkFenceGetSciSyncInfoNV,
    pHandle: c_void_p,
) -> int:
    return check(
        device.vkGetFenceSciSyncFenceNV(
            pGetSciSyncHandleInfo,
            pHandle,
        ), (0,), 'vkGetFenceSciSyncFenceNV'
    )

def vkGetFenceSciSyncObjNV(
    device: Device,
    pGetSciSyncHandleInfo: VkFenceGetSciSyncInfoNV,
    pHandle: c_void_p,
) -> int:
    return check(
        device.vkGetFenceSciSyncObjNV(
            pGetSciSyncHandleInfo,
            pHandle,
        ), (0,), 'vkGetFenceSciSyncObjNV'
    )

def vkImportFenceSciSyncFenceNV(
    device: Device,
    pImportFenceSciSyncInfo: VkImportFenceSciSyncInfoNV,
) -> int:
    return check(
        device.vkImportFenceSciSyncFenceNV(
            pImportFenceSciSyncInfo,
        ), (0,), 'vkImportFenceSciSyncFenceNV'
    )

def vkImportFenceSciSyncObjNV(
    device: Device,
    pImportFenceSciSyncInfo: VkImportFenceSciSyncInfoNV,
) -> int:
    return check(
        device.vkImportFenceSciSyncObjNV(
            pImportFenceSciSyncInfo,
        ), (0,), 'vkImportFenceSciSyncObjNV'
    )

def vkGetSemaphoreSciSyncObjNV(
    device: Device,
    pGetSciSyncInfo: VkSemaphoreGetSciSyncInfoNV,
    pHandle: c_void_p,
) -> int:
    return check(
        device.vkGetSemaphoreSciSyncObjNV(
            pGetSciSyncInfo,
            pHandle,
        ), (0,), 'vkGetSemaphoreSciSyncObjNV'
    )

def vkImportSemaphoreSciSyncObjNV(
    device: Device,
    pImportSemaphoreSciSyncInfo: VkImportSemaphoreSciSyncInfoNV,
) -> int:
    return check(
        device.vkImportSemaphoreSciSyncObjNV(
            pImportSemaphoreSciSyncInfo,
        ), (0,), 'vkImportSemaphoreSciSyncObjNV'
    )

def vkGetPhysicalDeviceSciSyncAttributesNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pSciSyncAttributesInfo: VkSciSyncAttributesInfoNV,
    pAttributes: c_void_p,
) -> int:
    return check(
        instance.vkGetPhysicalDeviceSciSyncAttributesNV(
            physicalDevice,
            pSciSyncAttributesInfo,
            pAttributes,
        ), (0,), 'vkGetPhysicalDeviceSciSyncAttributesNV'
    )

def vkCreateSemaphoreSciSyncPoolNV(
    device: Device,
    pCreateInfo: VkSemaphoreSciSyncPoolCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkSemaphoreSciSyncPoolNV:
    pSemaphorePool = VkSemaphoreSciSyncPoolNV()
    check(
        device.vkCreateSemaphoreSciSyncPoolNV(
            pCreateInfo,
            pAllocator,
            pSemaphorePool,
        ), (0,), 'vkCreateSemaphoreSciSyncPoolNV'
    )
    return pSemaphorePool

def vkDestroySemaphoreSciSyncPoolNV(
    device: Device,
    semaphorePool: VkSemaphoreSciSyncPoolNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroySemaphoreSciSyncPoolNV(
        semaphorePool,
        pAllocator,
    )

def vkReleaseDisplayEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    display: VkDisplayKHR,
) -> int:
    return check(
        instance.vkReleaseDisplayEXT(
            physicalDevice,
            display,
        ), (0,), 'vkReleaseDisplayEXT'
    )

def vkAcquireXlibDisplayEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    dpy: object,
    display: VkDisplayKHR,
) -> int:
    return check(
        instance.vkAcquireXlibDisplayEXT(
            physicalDevice,
            dpy,
            display,
        ), (0,), 'vkAcquireXlibDisplayEXT'
    )

def vkGetRandROutputDisplayEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    dpy: object,
    rrOutput: c_ulong,
) -> VkDisplayKHR:
    pDisplay = VkDisplayKHR()
    check(
        instance.vkGetRandROutputDisplayEXT(
            physicalDevice,
            dpy,
            rrOutput,
            pDisplay,
        ), (0,), 'vkGetRandROutputDisplayEXT'
    )
    return pDisplay

def vkAcquireWinrtDisplayNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    display: VkDisplayKHR,
) -> int:
    return check(
        instance.vkAcquireWinrtDisplayNV(
            physicalDevice,
            display,
        ), (0,), 'vkAcquireWinrtDisplayNV'
    )

def vkGetWinrtDisplayNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    deviceRelativeId: c_uint32,
) -> VkDisplayKHR:
    pDisplay = VkDisplayKHR()
    check(
        instance.vkGetWinrtDisplayNV(
            physicalDevice,
            deviceRelativeId,
            pDisplay,
        ), (0,), 'vkGetWinrtDisplayNV'
    )
    return pDisplay

def vkDisplayPowerControlEXT(
    device: Device,
    display: VkDisplayKHR,
    pDisplayPowerInfo: VkDisplayPowerInfoEXT,
) -> int:
    return check(
        device.vkDisplayPowerControlEXT(
            display,
            pDisplayPowerInfo,
        ), (0,), 'vkDisplayPowerControlEXT'
    )

def vkRegisterDeviceEventEXT(
    device: Device,
    pDeviceEventInfo: VkDeviceEventInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkFence:
    pFence = VkFence()
    check(
        device.vkRegisterDeviceEventEXT(
            pDeviceEventInfo,
            pAllocator,
            pFence,
        ), (0,), 'vkRegisterDeviceEventEXT'
    )
    return pFence

def vkRegisterDisplayEventEXT(
    device: Device,
    display: VkDisplayKHR,
    pDisplayEventInfo: VkDisplayEventInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkFence:
    pFence = VkFence()
    check(
        device.vkRegisterDisplayEventEXT(
            display,
            pDisplayEventInfo,
            pAllocator,
            pFence,
        ), (0,), 'vkRegisterDisplayEventEXT'
    )
    return pFence

def vkGetSwapchainCounterEXT(
    device: Device,
    swapchain: VkSwapchainKHR,
    counter: c_int32,
) -> object:
    _pCounterValue = c_uint64()
    _res = check(device.vkGetSwapchainCounterEXT(swapchain, counter, _pCounterValue), (0,), 'vkGetSwapchainCounterEXT')
    return _pCounterValue.value

def vkGetPhysicalDeviceSurfaceCapabilities2EXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    surface: VkSurfaceKHR,
) -> object:
    _pSurfaceCapabilities = VkSurfaceCapabilities2EXT()
    _res = check(instance.vkGetPhysicalDeviceSurfaceCapabilities2EXT(physicalDevice, surface, _pSurfaceCapabilities), (0,), 'vkGetPhysicalDeviceSurfaceCapabilities2EXT')
    return _pSurfaceCapabilities

def vkEnumeratePhysicalDeviceGroups(
    instance: Instance,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumeratePhysicalDeviceGroups(_count, None), (0, 5), 'vkEnumeratePhysicalDeviceGroups')
        if _count.value == 0:
            return []
        _items = (VkPhysicalDeviceGroupProperties * _count.value)()
        if check(instance.vkEnumeratePhysicalDeviceGroups(_count, _items), (0, 5), 'vkEnumeratePhysicalDeviceGroups') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDeviceGroupPeerMemoryFeatures(
    device: Device,
    heapIndex: c_uint32,
    localDeviceIndex: c_uint32,
    remoteDeviceIndex: c_uint32,
) -> object:
    _pPeerMemoryFeatures = c_uint32()
    device.vkGetDeviceGroupPeerMemoryFeatures(heapIndex, localDeviceIndex, remoteDeviceIndex, _pPeerMemoryFeatures)
    return _pPeerMemoryFeatures.value

def vkBindBufferMemory2(
    device: Device,
    pBindInfos: list[VkBindBufferMemoryInfo],
) -> int:
    _lens = {len(a) for a in (pBindInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBindBufferMemory2: pBindInfos must have the same length')
    bindInfoCount = _lens.pop() if _lens else 0
    _pBindInfos = (VkBindBufferMemoryInfo * bindInfoCount)(*pBindInfos) if pBindInfos is not None else None
    return check(device.vkBindBufferMemory2(bindInfoCount, _pBindInfos), (0,), 'vkBindBufferMemory2')

def vkBindImageMemory2(
    device: Device,
    pBindInfos: list[VkBindImageMemoryInfo],
) -> int:
    _lens = {len(a) for a in (pBindInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBindImageMemory2: pBindInfos must have the same length')
    bindInfoCount = _lens.pop() if _lens else 0
    _pBindInfos = (VkBindImageMemoryInfo * bindInfoCount)(*pBindInfos) if pBindInfos is not None else None
    return check(device.vkBindImageMemory2(bindInfoCount, _pBindInfos), (0,), 'vkBindImageMemory2')

def vkCmdSetDeviceMask(
    device: Device,
    commandBuffer: VkCommandBuffer,
    deviceMask: c_uint32,
):
    device.vkCmdSetDeviceMask(
        commandBuffer,
        deviceMask,
    )

def vkGetDeviceGroupPresentCapabilitiesKHR(
    device: Device,
) -> object:
    _pDeviceGroupPresentCapabilities = VkDeviceGroupPresentCapabilitiesKHR()
    _res = check(device.vkGetDeviceGroupPresentCapabilitiesKHR(_pDeviceGroupPresentCapabilities), (0,), 'vkGetDeviceGroupPresentCapabilitiesKHR')
    return _pDeviceGroupPresentCapabilities

def vkGetDeviceGroupSurfacePresentModesKHR(
    device: Device,
    surface: VkSurfaceKHR,
) -> object:
    _pModes = c_uint32()
    _res = check(device.vkGetDeviceGroupSurfacePresentModesKHR(surface, _pModes), (0,), 'vkGetDeviceGroupSurfacePresentModesKHR')
    return _pModes.value

def vkAcquireNextImage2KHR(
    device: Device,
    pAcquireInfo: VkAcquireNextImageInfoKHR,
) -> object:
    _pImageIndex = c_uint32()
    _res = check(device.vkAcquireNextImage2KHR(pAcquireInfo, _pImageIndex), (0, 2, 1, 1000001003), 'vkAcquireNextImage2KHR')
    return (_pImageIndex.value, _res)

def vkCmdDispatchBase(
    device: Device,
    commandBuffer: VkCommandBuffer,
    baseGroupX: c_uint32,
    baseGroupY: c_uint32,
    baseGroupZ: c_uint32,
    groupCountX: c_uint32,
    groupCountY: c_uint32,
    groupCountZ: c_uint32,
):
    device.vkCmdDispatchBase(
        commandBuffer,
        baseGroupX,
        baseGroupY,
        baseGroupZ,
        groupCountX,
        groupCountY,
        groupCountZ,
    )

def vkGetPhysicalDevicePresentRectanglesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    surface: VkSurfaceKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDevicePresentRectanglesKHR(physicalDevice, surface, _count, None), (0, 5), 'vkGetPhysicalDevicePresentRectanglesKHR')
        if _count.value == 0:
            return []
        _items = (VkRect2D * _count.value)()
        if check(instance.vkGetPhysicalDevicePresentRectanglesKHR(physicalDevice, surface, _count, _items), (0, 5), 'vkGetPhysicalDevicePresentRectanglesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateDescriptorUpdateTemplate(
    device: Device,
    pCreateInfo: VkDescriptorUpdateTemplateCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkDescriptorUpdateTemplate:
    pDescriptorUpdateTemplate = VkDescriptorUpdateTemplate()
    check(
        device.vkCreateDescriptorUpdateTemplate(
            pCreateInfo,
            pAllocator,
            pDescriptorUpdateTemplate,
        ), (0,), 'vkCreateDescriptorUpdateTemplate'
    )
    return pDescriptorUpdateTemplate

def vkDestroyDescriptorUpdateTemplate(
    device: Device,
    descriptorUpdateTemplate: VkDescriptorUpdateTemplate,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyDescriptorUpdateTemplate(
        descriptorUpdateTemplate,
        pAllocator,
    )

def vkUpdateDescriptorSetWithTemplate(
    device: Device,
    descriptorSet: VkDescriptorSet,
    descriptorUpdateTemplate: VkDescriptorUpdateTemplate,
    pData: c_void_p,
):
    device.vkUpdateDescriptorSetWithTemplate(
        descriptorSet,
        descriptorUpdateTemplate,
        pData,
    )

def vkCmdPushDescriptorSetWithTemplate(
    device: Device,
    commandBuffer: VkCommandBuffer,
    descriptorUpdateTemplate: VkDescriptorUpdateTemplate,
    layout: VkPipelineLayout,
    set: c_uint32,
    pData: c_void_p,
):
    device.vkCmdPushDescriptorSetWithTemplate(
        commandBuffer,
        descriptorUpdateTemplate,
        layout,
        set,
        pData,
    )

def vkSetHdrMetadataEXT(
    device: Device,
    pSwapchains: list[VkSwapchainKHR],
    pMetadata: list[VkHdrMetadataEXT],
):
    _lens = {len(a) for a in (pSwapchains, pMetadata,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkSetHdrMetadataEXT: pSwapchains, pMetadata must have the same length')
    swapchainCount = _lens.pop() if _lens else 0
    _pSwapchains = (VkSwapchainKHR * swapchainCount)(*pSwapchains) if pSwapchains is not None else None
    _pMetadata = (VkHdrMetadataEXT * swapchainCount)(*pMetadata) if pMetadata is not None else None
    device.vkSetHdrMetadataEXT(swapchainCount, _pSwapchains, _pMetadata)

def vkGetSwapchainStatusKHR(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> int:
    return check(
        device.vkGetSwapchainStatusKHR(
            swapchain,
        ), (0, 1000001003), 'vkGetSwapchainStatusKHR'
    )

def vkGetRefreshCycleDurationGOOGLE(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> object:
    _pDisplayTimingProperties = VkRefreshCycleDurationGOOGLE()
    _res = check(device.vkGetRefreshCycleDurationGOOGLE(swapchain, _pDisplayTimingProperties), (0,), 'vkGetRefreshCycleDurationGOOGLE')
    return _pDisplayTimingProperties

def vkGetPastPresentationTimingGOOGLE(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetPastPresentationTimingGOOGLE(swapchain, _count, None), (0, 5), 'vkGetPastPresentationTimingGOOGLE')
        if _count.value == 0:
            return []
        _items = (VkPastPresentationTimingGOOGLE * _count.value)()
        if check(device.vkGetPastPresentationTimingGOOGLE(swapchain, _count, _items), (0, 5), 'vkGetPastPresentationTimingGOOGLE') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateIOSSurfaceMVK(
    instance: Instance,
    pCreateInfo: VkIOSSurfaceCreateInfoMVK,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateIOSSurfaceMVK(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateIOSSurfaceMVK'
    )
    return pSurface

def vkCreateMacOSSurfaceMVK(
    instance: Instance,
    pCreateInfo: VkMacOSSurfaceCreateInfoMVK,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateMacOSSurfaceMVK(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateMacOSSurfaceMVK'
    )
    return pSurface

def vkCreateMetalSurfaceEXT(
    instance: Instance,
    pCreateInfo: VkMetalSurfaceCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateMetalSurfaceEXT(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateMetalSurfaceEXT'
    )
    return pSurface

def vkCmdSetViewportWScalingNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstViewport: c_uint32,
    pViewportWScalings: list[VkViewportWScalingNV],
):
    _lens = {len(a) for a in (pViewportWScalings,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetViewportWScalingNV: pViewportWScalings must have the same length')
    viewportCount = _lens.pop() if _lens else 0
    _pViewportWScalings = (VkViewportWScalingNV * viewportCount)(*pViewportWScalings) if pViewportWScalings is not None else None
    device.vkCmdSetViewportWScalingNV(commandBuffer, firstViewport, viewportCount, _pViewportWScalings)

def vkCmdSetDiscardRectangleEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstDiscardRectangle: c_uint32,
    pDiscardRectangles: list[VkRect2D],
):
    _lens = {len(a) for a in (pDiscardRectangles,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetDiscardRectangleEXT: pDiscardRectangles must have the same length')
    discardRectangleCount = _lens.pop() if _lens else 0
    _pDiscardRectangles = (VkRect2D * discardRectangleCount)(*pDiscardRectangles) if pDiscardRectangles is not None else None
    device.vkCmdSetDiscardRectangleEXT(commandBuffer, firstDiscardRectangle, discardRectangleCount, _pDiscardRectangles)

def vkCmdSetDiscardRectangleEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    discardRectangleEnable: c_uint32,
):
    device.vkCmdSetDiscardRectangleEnableEXT(
        commandBuffer,
        discardRectangleEnable,
    )

def vkCmdSetDiscardRectangleModeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    discardRectangleMode: c_int32,
):
    device.vkCmdSetDiscardRectangleModeEXT(
        commandBuffer,
        discardRectangleMode,
    )

def vkCmdSetSampleLocationsEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pSampleLocationsInfo: VkSampleLocationsInfoEXT,
):
    device.vkCmdSetSampleLocationsEXT(
        commandBuffer,
        pSampleLocationsInfo,
    )

def vkGetPhysicalDeviceMultisamplePropertiesEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    samples: c_int32,
) -> object:
    _pMultisampleProperties = VkMultisamplePropertiesEXT()
    instance.vkGetPhysicalDeviceMultisamplePropertiesEXT(physicalDevice, samples, _pMultisampleProperties)
    return _pMultisampleProperties

def vkGetPhysicalDeviceSurfaceCapabilities2KHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pSurfaceInfo: VkPhysicalDeviceSurfaceInfo2KHR,
) -> object:
    _pSurfaceCapabilities = VkSurfaceCapabilities2KHR()
    _res = check(instance.vkGetPhysicalDeviceSurfaceCapabilities2KHR(physicalDevice, pSurfaceInfo, _pSurfaceCapabilities), (0,), 'vkGetPhysicalDeviceSurfaceCapabilities2KHR')
    return _pSurfaceCapabilities

def vkGetPhysicalDeviceSurfaceFormats2KHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pSurfaceInfo: VkPhysicalDeviceSurfaceInfo2KHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceSurfaceFormats2KHR(physicalDevice, pSurfaceInfo, _count, None), (0, 5), 'vkGetPhysicalDeviceSurfaceFormats2KHR')
        if _count.value == 0:
            return []
        _items = (VkSurfaceFormat2KHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceSurfaceFormats2KHR(physicalDevice, pSurfaceInfo, _count, _items), (0, 5), 'vkGetPhysicalDeviceSurfaceFormats2KHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceDisplayProperties2KHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceDisplayProperties2KHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceDisplayProperties2KHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayProperties2KHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceDisplayProperties2KHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceDisplayProperties2KHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceDisplayPlaneProperties2KHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceDisplayPlaneProperties2KHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceDisplayPlaneProperties2KHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayPlaneProperties2KHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceDisplayPlaneProperties2KHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceDisplayPlaneProperties2KHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDisplayModeProperties2KHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    display: VkDisplayKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetDisplayModeProperties2KHR(physicalDevice, display, _count, None), (0, 5), 'vkGetDisplayModeProperties2KHR')
        if _count.value == 0:
            return []
        _items = (VkDisplayModeProperties2KHR * _count.value)()
        if check(instance.vkGetDisplayModeProperties2KHR(physicalDevice, display, _count, _items), (0, 5), 'vkGetDisplayModeProperties2KHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDisplayPlaneCapabilities2KHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pDisplayPlaneInfo: VkDisplayPlaneInfo2KHR,
) -> object:
    _pCapabilities = VkDisplayPlaneCapabilities2KHR()
    _res = check(instance.vkGetDisplayPlaneCapabilities2KHR(physicalDevice, pDisplayPlaneInfo, _pCapabilities), (0,), 'vkGetDisplayPlaneCapabilities2KHR')
    return _pCapabilities

def vkGetBufferMemoryRequirements2(
    device: Device,
    pInfo: VkBufferMemoryRequirementsInfo2,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetBufferMemoryRequirements2(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkGetImageMemoryRequirements2(
    device: Device,
    pInfo: VkImageMemoryRequirementsInfo2,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetImageMemoryRequirements2(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkGetImageSparseMemoryRequirements2(
    device: Device,
    pInfo: VkImageSparseMemoryRequirementsInfo2,
) -> list:
    _count = c_uint32(0)
    device.vkGetImageSparseMemoryRequirements2(pInfo, _count, None)
    if _count.value == 0:
        return []
    _items = (VkSparseImageMemoryRequirements2 * _count.value)()
    device.vkGetImageSparseMemoryRequirements2(pInfo, _count, _items)
    return list(_items)[:_count.value]

def vkGetDeviceBufferMemoryRequirements(
    device: Device,
    pInfo: VkDeviceBufferMemoryRequirements,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetDeviceBufferMemoryRequirements(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkGetDeviceImageMemoryRequirements(
    device: Device,
    pInfo: VkDeviceImageMemoryRequirements,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetDeviceImageMemoryRequirements(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkGetDeviceImageSparseMemoryRequirements(
    device: Device,
    pInfo: VkDeviceImageMemoryRequirements,
) -> list:
    _count = c_uint32(0)
    device.vkGetDeviceImageSparseMemoryRequirements(pInfo, _count, None)
    if _count.value == 0:
        return []
    _items = (VkSparseImageMemoryRequirements2 * _count.value)()
    device.vkGetDeviceImageSparseMemoryRequirements(pInfo, _count, _items)
    return list(_items)[:_count.value]

def vkCreateSamplerYcbcrConversion(
    device: Device,
    pCreateInfo: VkSamplerYcbcrConversionCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkSamplerYcbcrConversion:
    pYcbcrConversion = VkSamplerYcbcrConversion()
    check(
        device.vkCreateSamplerYcbcrConversion(
            pCreateInfo,
            pAllocator,
            pYcbcrConversion,
        ), (0,), 'vkCreateSamplerYcbcrConversion'
    )
    return pYcbcrConversion

def vkDestroySamplerYcbcrConversion(
    device: Device,
    ycbcrConversion: VkSamplerYcbcrConversion,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroySamplerYcbcrConversion(
        ycbcrConversion,
        pAllocator,
    )

def vkGetDeviceQueue2(
    device: Device,
    pQueueInfo: VkDeviceQueueInfo2,
) -> VkQueue:
    pQueue = VkQueue()
    device.vkGetDeviceQueue2(
        pQueueInfo,
        pQueue,
    )
    return pQueue

def vkCreateValidationCacheEXT(
    device: Device,
    pCreateInfo: VkValidationCacheCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkValidationCacheEXT:
    pValidationCache = VkValidationCacheEXT()
    check(
        device.vkCreateValidationCacheEXT(
            pCreateInfo,
            pAllocator,
            pValidationCache,
        ), (0,), 'vkCreateValidationCacheEXT'
    )
    return pValidationCache

def vkDestroyValidationCacheEXT(
    device: Device,
    validationCache: VkValidationCacheEXT,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyValidationCacheEXT(
        validationCache,
        pAllocator,
    )

def vkGetValidationCacheDataEXT(
    device: Device,
    validationCache: VkValidationCacheEXT,
    pDataSize: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetValidationCacheDataEXT(
            validationCache,
            pDataSize,
            pData,
        ), (0, 5), 'vkGetValidationCacheDataEXT'
    )

def vkMergeValidationCachesEXT(
    device: Device,
    dstCache: VkValidationCacheEXT,
    pSrcCaches: list[VkValidationCacheEXT],
) -> int:
    _lens = {len(a) for a in (pSrcCaches,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkMergeValidationCachesEXT: pSrcCaches must have the same length')
    srcCacheCount = _lens.pop() if _lens else 0
    _pSrcCaches = (VkValidationCacheEXT * srcCacheCount)(*pSrcCaches) if pSrcCaches is not None else None
    return check(device.vkMergeValidationCachesEXT(dstCache, srcCacheCount, _pSrcCaches), (0,), 'vkMergeValidationCachesEXT')

def vkGetDescriptorSetLayoutSupport(
    device: Device,
    pCreateInfo: VkDescriptorSetLayoutCreateInfo,
) -> object:
    _pSupport = VkDescriptorSetLayoutSupport()
    device.vkGetDescriptorSetLayoutSupport(pCreateInfo, _pSupport)
    return _pSupport

def vkGetSwapchainGrallocUsageANDROID(
    device: Device,
    format: c_int32,
    imageUsage: c_uint32,
) -> object:
    _grallocUsage = c_int()
    _res = check(device.vkGetSwapchainGrallocUsageANDROID(format, imageUsage, _grallocUsage), (), 'vkGetSwapchainGrallocUsageANDROID')
    return _grallocUsage.value

def vkGetSwapchainGrallocUsage2ANDROID(
    device: Device,
    format: c_int32,
    imageUsage: c_uint32,
    swapchainImageUsage: c_uint32,
) -> object:
    _grallocConsumerUsage = c_uint64()
    _grallocProducerUsage = c_uint64()
    _res = check(device.vkGetSwapchainGrallocUsage2ANDROID(format, imageUsage, swapchainImageUsage, _grallocConsumerUsage, _grallocProducerUsage), (), 'vkGetSwapchainGrallocUsage2ANDROID')
    return (_grallocConsumerUsage.value, _grallocProducerUsage.value)

def vkAcquireImageANDROID(
    device: Device,
    image: VkImage,
    nativeFenceFd: c_int,
    semaphore: VkSemaphore,
    fence: VkFence,
) -> int:
    return check(
        device.vkAcquireImageANDROID(
            image,
            nativeFenceFd,
            semaphore,
            fence,
        ), (), 'vkAcquireImageANDROID'
    )

def vkQueueSignalReleaseImageANDROID(
    device: Device,
    queue: VkQueue,
    pWaitSemaphores: list[VkSemaphore],
    image: VkImage,
    pNativeFenceFd: c_int,
) -> int:
    _lens = {len(a) for a in (pWaitSemaphores,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkQueueSignalReleaseImageANDROID: pWaitSemaphores must have the same length')
    waitSemaphoreCount = _lens.pop() if _lens else 0
    _pWaitSemaphores = (VkSemaphore * waitSemaphoreCount)(*pWaitSemaphores) if pWaitSemaphores is not None else None
    return check(device.vkQueueSignalReleaseImageANDROID(queue, waitSemaphoreCount, _pWaitSemaphores, image, pNativeFenceFd), (), 'vkQueueSignalReleaseImageANDROID')

def vkGetShaderInfoAMD(
    device: Device,
    pipeline: VkPipeline,
    shaderStage: c_int32,
    infoType: c_int32,
    pInfoSize: c_size_t,
    pInfo: c_void_p,
) -> int:
    return check(
        device.vkGetShaderInfoAMD(
            pipeline,
            shaderStage,
            infoType,
            pInfoSize,
            pInfo,
        ), (0, 5), 'vkGetShaderInfoAMD'
    )

def vkSetLocalDimmingAMD(
    device: Device,
    swapChain: VkSwapchainKHR,
    localDimmingEnable: c_uint32,
):
    device.vkSetLocalDimmingAMD(
        swapChain,
        localDimmingEnable,
    )

def vkGetPhysicalDeviceCalibrateableTimeDomainsKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceCalibrateableTimeDomainsKHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceCalibrateableTimeDomainsKHR')
        if _count.value == 0:
            return []
        _items = (c_int32 * _count.value)()
        if check(instance.vkGetPhysicalDeviceCalibrateableTimeDomainsKHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceCalibrateableTimeDomainsKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetCalibratedTimestampsKHR(
    device: Device,
    pTimestampInfos: list[VkCalibratedTimestampInfoKHR],
    pMaxDeviation: c_uint64,
) -> list:
    _lens = {len(a) for a in (pTimestampInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkGetCalibratedTimestampsKHR: pTimestampInfos must have the same length')
    timestampCount = _lens.pop() if _lens else 0
    _pTimestampInfos = (VkCalibratedTimestampInfoKHR * timestampCount)(*pTimestampInfos) if pTimestampInfos is not None else None
    _pTimestamps = (c_uint64 * timestampCount)()
    check(device.vkGetCalibratedTimestampsKHR(timestampCount, _pTimestampInfos, _pTimestamps, pMaxDeviation), (0,), 'vkGetCalibratedTimestampsKHR')
    return list(_pTimestamps)

def vkSetDebugUtilsObjectNameEXT(
    device: Device,
    pNameInfo: VkDebugUtilsObjectNameInfoEXT,
) -> int:
    return check(
        device.vkSetDebugUtilsObjectNameEXT(
            pNameInfo,
        ), (0,), 'vkSetDebugUtilsObjectNameEXT'
    )

def vkSetDebugUtilsObjectTagEXT(
    device: Device,
    pTagInfo: VkDebugUtilsObjectTagInfoEXT,
) -> int:
    return check(
        device.vkSetDebugUtilsObjectTagEXT(
            pTagInfo,
        ), (0,), 'vkSetDebugUtilsObjectTagEXT'
    )

def vkQueueBeginDebugUtilsLabelEXT(
    device: Device,
    queue: VkQueue,
    pLabelInfo: VkDebugUtilsLabelEXT,
):
    device.vkQueueBeginDebugUtilsLabelEXT(
        queue,
        pLabelInfo,
    )

def vkQueueEndDebugUtilsLabelEXT(
    device: Device,
    queue: VkQueue,
):
    device.vkQueueEndDebugUtilsLabelEXT(
        queue,
    )

def vkQueueInsertDebugUtilsLabelEXT(
    device: Device,
    queue: VkQueue,
    pLabelInfo: VkDebugUtilsLabelEXT,
):
    device.vkQueueInsertDebugUtilsLabelEXT(
        queue,
        pLabelInfo,
    )

def vkCmdBeginDebugUtilsLabelEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pLabelInfo: VkDebugUtilsLabelEXT,
):
    device.vkCmdBeginDebugUtilsLabelEXT(
        commandBuffer,
        pLabelInfo,
    )

def vkCmdEndDebugUtilsLabelEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdEndDebugUtilsLabelEXT(
        commandBuffer,
    )

def vkCmdInsertDebugUtilsLabelEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pLabelInfo: VkDebugUtilsLabelEXT,
):
    device.vkCmdInsertDebugUtilsLabelEXT(
        commandBuffer,
        pLabelInfo,
    )

def vkCreateDebugUtilsMessengerEXT(
    instance: Instance,
    pCreateInfo: VkDebugUtilsMessengerCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkDebugUtilsMessengerEXT:
    pMessenger = VkDebugUtilsMessengerEXT()
    check(
        instance.vkCreateDebugUtilsMessengerEXT(
            pCreateInfo,
            pAllocator,
            pMessenger,
        ), (0,), 'vkCreateDebugUtilsMessengerEXT'
    )
    return pMessenger

def vkDestroyDebugUtilsMessengerEXT(
    instance: Instance,
    messenger: VkDebugUtilsMessengerEXT,
    pAllocator: VkAllocationCallbacks,
):
    instance.vkDestroyDebugUtilsMessengerEXT(
        messenger,
        pAllocator,
    )

def vkSubmitDebugUtilsMessageEXT(
    instance: Instance,
    messageSeverity: c_int32,
    messageTypes: c_uint32,
    pCallbackData: VkDebugUtilsMessengerCallbackDataEXT,
):
    instance.vkSubmitDebugUtilsMessageEXT(
        messageSeverity,
        messageTypes,
        pCallbackData,
    )

def vkGetMemoryHostPointerPropertiesEXT(
    device: Device,
    handleType: c_int32,
    pHostPointer: c_void_p,
) -> object:
    _pMemoryHostPointerProperties = VkMemoryHostPointerPropertiesEXT()
    _res = check(device.vkGetMemoryHostPointerPropertiesEXT(handleType, pHostPointer, _pMemoryHostPointerProperties), (0,), 'vkGetMemoryHostPointerPropertiesEXT')
    return _pMemoryHostPointerProperties

def vkCmdWriteBufferMarkerAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineStage: c_int32,
    dstBuffer: VkBuffer,
    dstOffset: c_uint64,
    marker: c_uint32,
):
    device.vkCmdWriteBufferMarkerAMD(
        commandBuffer,
        pipelineStage,
        dstBuffer,
        dstOffset,
        marker,
    )

def vkCreateRenderPass2(
    device: Device,
    pCreateInfo: VkRenderPassCreateInfo2,
    pAllocator: VkAllocationCallbacks,
) -> VkRenderPass:
    pRenderPass = VkRenderPass()
    check(
        device.vkCreateRenderPass2(
            pCreateInfo,
            pAllocator,
            pRenderPass,
        ), (0,), 'vkCreateRenderPass2'
    )
    return pRenderPass

def vkCmdBeginRenderPass2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRenderPassBegin: VkRenderPassBeginInfo,
    pSubpassBeginInfo: VkSubpassBeginInfo,
):
    device.vkCmdBeginRenderPass2(
        commandBuffer,
        pRenderPassBegin,
        pSubpassBeginInfo,
    )

def vkCmdNextSubpass2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pSubpassBeginInfo: VkSubpassBeginInfo,
    pSubpassEndInfo: VkSubpassEndInfo,
):
    device.vkCmdNextSubpass2(
        commandBuffer,
        pSubpassBeginInfo,
        pSubpassEndInfo,
    )

def vkCmdEndRenderPass2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pSubpassEndInfo: VkSubpassEndInfo,
):
    device.vkCmdEndRenderPass2(
        commandBuffer,
        pSubpassEndInfo,
    )

def vkGetSemaphoreCounterValue(
    device: Device,
    semaphore: VkSemaphore,
) -> object:
    _pValue = c_uint64()
    _res = check(device.vkGetSemaphoreCounterValue(semaphore, _pValue), (0,), 'vkGetSemaphoreCounterValue')
    return _pValue.value

def vkWaitSemaphores(
    device: Device,
    pWaitInfo: VkSemaphoreWaitInfo,
    timeout: c_uint64,
) -> int:
    return check(
        device.vkWaitSemaphores(
            pWaitInfo,
            timeout,
        ), (0, 2), 'vkWaitSemaphores'
    )

def vkSignalSemaphore(
    device: Device,
    pSignalInfo: VkSemaphoreSignalInfo,
) -> int:
    return check(
        device.vkSignalSemaphore(
            pSignalInfo,
        ), (0,), 'vkSignalSemaphore'
    )

def vkGetAndroidHardwareBufferPropertiesANDROID(
    device: Device,
    buffer: object,
) -> object:
    _pProperties = VkAndroidHardwareBufferPropertiesANDROID()
    _res = check(device.vkGetAndroidHardwareBufferPropertiesANDROID(buffer, _pProperties), (0,), 'vkGetAndroidHardwareBufferPropertiesANDROID')
    return _pProperties

def vkGetMemoryAndroidHardwareBufferANDROID(
    device: Device,
    pInfo: VkMemoryGetAndroidHardwareBufferInfoANDROID,
    pBuffer: object,
) -> int:
    return check(
        device.vkGetMemoryAndroidHardwareBufferANDROID(
            pInfo,
            pBuffer,
        ), (0,), 'vkGetMemoryAndroidHardwareBufferANDROID'
    )

def vkCmdDrawIndirectCount(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    countBuffer: VkBuffer,
    countBufferOffset: c_uint64,
    maxDrawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawIndirectCount(
        commandBuffer,
        buffer,
        offset,
        countBuffer,
        countBufferOffset,
        maxDrawCount,
        stride,
    )

def vkCmdDrawIndexedIndirectCount(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    countBuffer: VkBuffer,
    countBufferOffset: c_uint64,
    maxDrawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawIndexedIndirectCount(
        commandBuffer,
        buffer,
        offset,
        countBuffer,
        countBufferOffset,
        maxDrawCount,
        stride,
    )

def vkCmdSetCheckpointNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCheckpointMarker: c_void_p,
):
    device.vkCmdSetCheckpointNV(
        commandBuffer,
        pCheckpointMarker,
    )

def vkGetQueueCheckpointDataNV(
    device: Device,
    queue: VkQueue,
) -> list:
    _count = c_uint32(0)
    device.vkGetQueueCheckpointDataNV(queue, _count, None)
    if _count.value == 0:
        return []
    _items = (VkCheckpointDataNV * _count.value)()
    device.vkGetQueueCheckpointDataNV(queue, _count, _items)
    return list(_items)[:_count.value]

def vkCmdBindTransformFeedbackBuffersEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstBinding: c_uint32,
    pBuffers: list[VkBuffer],
    pOffsets: list[c_uint64],
    pSizes: list[c_uint64],
):
    _lens = {len(a) for a in (pBuffers, pOffsets, pSizes,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindTransformFeedbackBuffersEXT: pBuffers, pOffsets, pSizes must have the same length')
    bindingCount = _lens.pop() if _lens else 0
    _pBuffers = (VkBuffer * bindingCount)(*pBuffers) if pBuffers is not None else None
    _pOffsets = (c_uint64 * bindingCount)(*pOffsets) if pOffsets is not None else None
    _pSizes = (c_uint64 * bindingCount)(*pSizes) if pSizes is not None else None
    device.vkCmdBindTransformFeedbackBuffersEXT(commandBuffer, firstBinding, bindingCount, _pBuffers, _pOffsets, _pSizes)

def vkCmdBeginTransformFeedbackEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstCounterBuffer: c_uint32,
    pCounterBuffers: list[VkBuffer],
    pCounterBufferOffsets: list[c_uint64],
):
    _lens = {len(a) for a in (pCounterBuffers, pCounterBufferOffsets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBeginTransformFeedbackEXT: pCounterBuffers, pCounterBufferOffsets must have the same length')
    counterBufferCount = _lens.pop() if _lens else 0
    _pCounterBuffers = (VkBuffer * counterBufferCount)(*pCounterBuffers) if pCounterBuffers is not None else None
    _pCounterBufferOffsets = (c_uint64 * counterBufferCount)(*pCounterBufferOffsets) if pCounterBufferOffsets is not None else None
    device.vkCmdBeginTransformFeedbackEXT(commandBuffer, firstCounterBuffer, counterBufferCount, _pCounterBuffers, _pCounterBufferOffsets)

def vkCmdEndTransformFeedbackEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstCounterBuffer: c_uint32,
    pCounterBuffers: list[VkBuffer],
    pCounterBufferOffsets: list[c_uint64],
):
    _lens = {len(a) for a in (pCounterBuffers, pCounterBufferOffsets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdEndTransformFeedbackEXT: pCounterBuffers, pCounterBufferOffsets must have the same length')
    counterBufferCount = _lens.pop() if _lens else 0
    _pCounterBuffers = (VkBuffer * counterBufferCount)(*pCounterBuffers) if pCounterBuffers is not None else None
    _pCounterBufferOffsets = (c_uint64 * counterBufferCount)(*pCounterBufferOffsets) if pCounterBufferOffsets is not None else None
    device.vkCmdEndTransformFeedbackEXT(commandBuffer, firstCounterBuffer, counterBufferCount, _pCounterBuffers, _pCounterBufferOffsets)

def vkCmdBeginQueryIndexedEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    query: c_uint32,
    flags: c_uint32,
    index: c_uint32,
):
    device.vkCmdBeginQueryIndexedEXT(
        commandBuffer,
        queryPool,
        query,
        flags,
        index,
    )

def vkCmdEndQueryIndexedEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    query: c_uint32,
    index: c_uint32,
):
    device.vkCmdEndQueryIndexedEXT(
        commandBuffer,
        queryPool,
        query,
        index,
    )

def vkCmdDrawIndirectByteCountEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    instanceCount: c_uint32,
    firstInstance: c_uint32,
    counterBuffer: VkBuffer,
    counterBufferOffset: c_uint64,
    counterOffset: c_uint32,
    vertexStride: c_uint32,
):
    device.vkCmdDrawIndirectByteCountEXT(
        commandBuffer,
        instanceCount,
        firstInstance,
        counterBuffer,
        counterBufferOffset,
        counterOffset,
        vertexStride,
    )

def vkCmdSetExclusiveScissorNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstExclusiveScissor: c_uint32,
    pExclusiveScissors: list[VkRect2D],
):
    _lens = {len(a) for a in (pExclusiveScissors,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetExclusiveScissorNV: pExclusiveScissors must have the same length')
    exclusiveScissorCount = _lens.pop() if _lens else 0
    _pExclusiveScissors = (VkRect2D * exclusiveScissorCount)(*pExclusiveScissors) if pExclusiveScissors is not None else None
    device.vkCmdSetExclusiveScissorNV(commandBuffer, firstExclusiveScissor, exclusiveScissorCount, _pExclusiveScissors)

def vkCmdSetExclusiveScissorEnableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstExclusiveScissor: c_uint32,
    pExclusiveScissorEnables: list[c_uint32],
):
    _lens = {len(a) for a in (pExclusiveScissorEnables,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetExclusiveScissorEnableNV: pExclusiveScissorEnables must have the same length')
    exclusiveScissorCount = _lens.pop() if _lens else 0
    _pExclusiveScissorEnables = (c_uint32 * exclusiveScissorCount)(*pExclusiveScissorEnables) if pExclusiveScissorEnables is not None else None
    device.vkCmdSetExclusiveScissorEnableNV(commandBuffer, firstExclusiveScissor, exclusiveScissorCount, _pExclusiveScissorEnables)

def vkCmdBindShadingRateImageNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    imageView: VkImageView,
    imageLayout: c_int32,
):
    device.vkCmdBindShadingRateImageNV(
        commandBuffer,
        imageView,
        imageLayout,
    )

def vkCmdSetViewportShadingRatePaletteNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstViewport: c_uint32,
    pShadingRatePalettes: list[VkShadingRatePaletteNV],
):
    _lens = {len(a) for a in (pShadingRatePalettes,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetViewportShadingRatePaletteNV: pShadingRatePalettes must have the same length')
    viewportCount = _lens.pop() if _lens else 0
    _pShadingRatePalettes = (VkShadingRatePaletteNV * viewportCount)(*pShadingRatePalettes) if pShadingRatePalettes is not None else None
    device.vkCmdSetViewportShadingRatePaletteNV(commandBuffer, firstViewport, viewportCount, _pShadingRatePalettes)

def vkCmdSetCoarseSampleOrderNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    sampleOrderType: c_int32,
    pCustomSampleOrders: list[VkCoarseSampleOrderCustomNV],
):
    _lens = {len(a) for a in (pCustomSampleOrders,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetCoarseSampleOrderNV: pCustomSampleOrders must have the same length')
    customSampleOrderCount = _lens.pop() if _lens else 0
    _pCustomSampleOrders = (VkCoarseSampleOrderCustomNV * customSampleOrderCount)(*pCustomSampleOrders) if pCustomSampleOrders is not None else None
    device.vkCmdSetCoarseSampleOrderNV(commandBuffer, sampleOrderType, customSampleOrderCount, _pCustomSampleOrders)

def vkCmdDrawMeshTasksNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    taskCount: c_uint32,
    firstTask: c_uint32,
):
    device.vkCmdDrawMeshTasksNV(
        commandBuffer,
        taskCount,
        firstTask,
    )

def vkCmdDrawMeshTasksIndirectNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    drawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawMeshTasksIndirectNV(
        commandBuffer,
        buffer,
        offset,
        drawCount,
        stride,
    )

def vkCmdDrawMeshTasksIndirectCountNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    countBuffer: VkBuffer,
    countBufferOffset: c_uint64,
    maxDrawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawMeshTasksIndirectCountNV(
        commandBuffer,
        buffer,
        offset,
        countBuffer,
        countBufferOffset,
        maxDrawCount,
        stride,
    )

def vkCmdDrawMeshTasksEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    groupCountX: c_uint32,
    groupCountY: c_uint32,
    groupCountZ: c_uint32,
):
    device.vkCmdDrawMeshTasksEXT(
        commandBuffer,
        groupCountX,
        groupCountY,
        groupCountZ,
    )

def vkCmdDrawMeshTasksIndirectEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    drawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawMeshTasksIndirectEXT(
        commandBuffer,
        buffer,
        offset,
        drawCount,
        stride,
    )

def vkCmdDrawMeshTasksIndirectCountEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    countBuffer: VkBuffer,
    countBufferOffset: c_uint64,
    maxDrawCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDrawMeshTasksIndirectCountEXT(
        commandBuffer,
        buffer,
        offset,
        countBuffer,
        countBufferOffset,
        maxDrawCount,
        stride,
    )

def vkCompileDeferredNV(
    device: Device,
    pipeline: VkPipeline,
    shader: c_uint32,
) -> int:
    return check(
        device.vkCompileDeferredNV(
            pipeline,
            shader,
        ), (0,), 'vkCompileDeferredNV'
    )

def vkCreateAccelerationStructureNV(
    device: Device,
    pCreateInfo: VkAccelerationStructureCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkAccelerationStructureNV:
    pAccelerationStructure = VkAccelerationStructureNV()
    check(
        device.vkCreateAccelerationStructureNV(
            pCreateInfo,
            pAllocator,
            pAccelerationStructure,
        ), (0,), 'vkCreateAccelerationStructureNV'
    )
    return pAccelerationStructure

def vkCmdBindInvocationMaskHUAWEI(
    device: Device,
    commandBuffer: VkCommandBuffer,
    imageView: VkImageView,
    imageLayout: c_int32,
):
    device.vkCmdBindInvocationMaskHUAWEI(
        commandBuffer,
        imageView,
        imageLayout,
    )

def vkDestroyAccelerationStructureKHR(
    device: Device,
    accelerationStructure: VkAccelerationStructureKHR,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyAccelerationStructureKHR(
        accelerationStructure,
        pAllocator,
    )

def vkDestroyAccelerationStructureNV(
    device: Device,
    accelerationStructure: VkAccelerationStructureNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyAccelerationStructureNV(
        accelerationStructure,
        pAllocator,
    )

def vkGetAccelerationStructureMemoryRequirementsNV(
    device: Device,
    pInfo: VkAccelerationStructureMemoryRequirementsInfoNV,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetAccelerationStructureMemoryRequirementsNV(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkBindAccelerationStructureMemoryNV(
    device: Device,
    pBindInfos: list[VkBindAccelerationStructureMemoryInfoNV],
) -> int:
    _lens = {len(a) for a in (pBindInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBindAccelerationStructureMemoryNV: pBindInfos must have the same length')
    bindInfoCount = _lens.pop() if _lens else 0
    _pBindInfos = (VkBindAccelerationStructureMemoryInfoNV * bindInfoCount)(*pBindInfos) if pBindInfos is not None else None
    return check(device.vkBindAccelerationStructureMemoryNV(bindInfoCount, _pBindInfos), (0,), 'vkBindAccelerationStructureMemoryNV')

def vkCmdCopyAccelerationStructureNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    dst: VkAccelerationStructureNV,
    src: VkAccelerationStructureNV,
    mode: c_int32,
):
    device.vkCmdCopyAccelerationStructureNV(
        commandBuffer,
        dst,
        src,
        mode,
    )

def vkCmdCopyAccelerationStructureKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkCopyAccelerationStructureInfoKHR,
):
    device.vkCmdCopyAccelerationStructureKHR(
        commandBuffer,
        pInfo,
    )

def vkCopyAccelerationStructureKHR(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfo: VkCopyAccelerationStructureInfoKHR,
) -> int:
    return check(
        device.vkCopyAccelerationStructureKHR(
            deferredOperation,
            pInfo,
        ), (0, 1000268002, 1000268003), 'vkCopyAccelerationStructureKHR'
    )

def vkCmdCopyAccelerationStructureToMemoryKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkCopyAccelerationStructureToMemoryInfoKHR,
):
    device.vkCmdCopyAccelerationStructureToMemoryKHR(
        commandBuffer,
        pInfo,
    )

def vkCopyAccelerationStructureToMemoryKHR(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfo: VkCopyAccelerationStructureToMemoryInfoKHR,
) -> int:
    return check(
        device.vkCopyAccelerationStructureToMemoryKHR(
            deferredOperation,
            pInfo,
        ), (0, 1000268002, 1000268003), 'vkCopyAccelerationStructureToMemoryKHR'
    )

def vkCmdCopyMemoryToAccelerationStructureKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkCopyMemoryToAccelerationStructureInfoKHR,
):
    device.vkCmdCopyMemoryToAccelerationStructureKHR(
        commandBuffer,
        pInfo,
    )

def vkCopyMemoryToAccelerationStructureKHR(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfo: VkCopyMemoryToAccelerationStructureInfoKHR,
) -> int:
    return check(
        device.vkCopyMemoryToAccelerationStructureKHR(
            deferredOperation,
            pInfo,
        ), (0, 1000268002, 1000268003), 'vkCopyMemoryToAccelerationStructureKHR'
    )

def vkCmdWriteAccelerationStructuresPropertiesKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pAccelerationStructures: list[VkAccelerationStructureKHR],
    queryType: c_int32,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
):
    _lens = {len(a) for a in (pAccelerationStructures,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWriteAccelerationStructuresPropertiesKHR: pAccelerationStructures must have the same length')
    accelerationStructureCount = _lens.pop() if _lens else 0
    _pAccelerationStructures = (VkAccelerationStructureKHR * accelerationStructureCount)(*pAccelerationStructures) if pAccelerationStructures is not None else None
    device.vkCmdWriteAccelerationStructuresPropertiesKHR(commandBuffer, accelerationStructureCount, _pAccelerationStructures, queryType, queryPool, firstQuery)

def vkCmdWriteAccelerationStructuresPropertiesNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pAccelerationStructures: list[VkAccelerationStructureNV],
    queryType: c_int32,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
):
    _lens = {len(a) for a in (pAccelerationStructures,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWriteAccelerationStructuresPropertiesNV: pAccelerationStructures must have the same length')
    accelerationStructureCount = _lens.pop() if _lens else 0
    _pAccelerationStructures = (VkAccelerationStructureNV * accelerationStructureCount)(*pAccelerationStructures) if pAccelerationStructures is not None else None
    device.vkCmdWriteAccelerationStructuresPropertiesNV(commandBuffer, accelerationStructureCount, _pAccelerationStructures, queryType, queryPool, firstQuery)

def vkCmdBuildAccelerationStructureNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkAccelerationStructureInfoNV,
    instanceData: VkBuffer,
    instanceOffset: c_uint64,
    update: c_uint32,
    dst: VkAccelerationStructureNV,
    src: VkAccelerationStructureNV,
    scratch: VkBuffer,
    scratchOffset: c_uint64,
):
    device.vkCmdBuildAccelerationStructureNV(
        commandBuffer,
        pInfo,
        instanceData,
        instanceOffset,
        update,
        dst,
        src,
        scratch,
        scratchOffset,
    )

def vkWriteAccelerationStructuresPropertiesKHR(
    device: Device,
    pAccelerationStructures: list[VkAccelerationStructureKHR],
    queryType: c_int32,
    dataSize: c_size_t,
    pData: c_void_p,
    stride: c_size_t,
) -> int:
    _lens = {len(a) for a in (pAccelerationStructures,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkWriteAccelerationStructuresPropertiesKHR: pAccelerationStructures must have the same length')
    accelerationStructureCount = _lens.pop() if _lens else 0
    _pAccelerationStructures = (VkAccelerationStructureKHR * accelerationStructureCount)(*pAccelerationStructures) if pAccelerationStructures is not None else None
    return check(device.vkWriteAccelerationStructuresPropertiesKHR(accelerationStructureCount, _pAccelerationStructures, queryType, dataSize, pData, stride), (0,), 'vkWriteAccelerationStructuresPropertiesKHR')

def vkCmdTraceRaysKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRaygenShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    pMissShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    pHitShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    pCallableShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    width: c_uint32,
    height: c_uint32,
    depth: c_uint32,
):
    device.vkCmdTraceRaysKHR(
        commandBuffer,
        pRaygenShaderBindingTable,
        pMissShaderBindingTable,
        pHitShaderBindingTable,
        pCallableShaderBindingTable,
        width,
        height,
        depth,
    )

def vkCmdTraceRaysNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    raygenShaderBindingTableBuffer: VkBuffer,
    raygenShaderBindingOffset: c_uint64,
    missShaderBindingTableBuffer: VkBuffer,
    missShaderBindingOffset: c_uint64,
    missShaderBindingStride: c_uint64,
    hitShaderBindingTableBuffer: VkBuffer,
    hitShaderBindingOffset: c_uint64,
    hitShaderBindingStride: c_uint64,
    callableShaderBindingTableBuffer: VkBuffer,
    callableShaderBindingOffset: c_uint64,
    callableShaderBindingStride: c_uint64,
    width: c_uint32,
    height: c_uint32,
    depth: c_uint32,
):
    device.vkCmdTraceRaysNV(
        commandBuffer,
        raygenShaderBindingTableBuffer,
        raygenShaderBindingOffset,
        missShaderBindingTableBuffer,
        missShaderBindingOffset,
        missShaderBindingStride,
        hitShaderBindingTableBuffer,
        hitShaderBindingOffset,
        hitShaderBindingStride,
        callableShaderBindingTableBuffer,
        callableShaderBindingOffset,
        callableShaderBindingStride,
        width,
        height,
        depth,
    )

def vkGetRayTracingShaderGroupHandlesKHR(
    device: Device,
    pipeline: VkPipeline,
    firstGroup: c_uint32,
    groupCount: c_uint32,
    dataSize: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetRayTracingShaderGroupHandlesKHR(
            pipeline,
            firstGroup,
            groupCount,
            dataSize,
            pData,
        ), (0,), 'vkGetRayTracingShaderGroupHandlesKHR'
    )

def vkGetRayTracingCaptureReplayShaderGroupHandlesKHR(
    device: Device,
    pipeline: VkPipeline,
    firstGroup: c_uint32,
    groupCount: c_uint32,
    dataSize: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetRayTracingCaptureReplayShaderGroupHandlesKHR(
            pipeline,
            firstGroup,
            groupCount,
            dataSize,
            pData,
        ), (0,), 'vkGetRayTracingCaptureReplayShaderGroupHandlesKHR'
    )

def vkGetAccelerationStructureHandleNV(
    device: Device,
    accelerationStructure: VkAccelerationStructureNV,
    dataSize: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetAccelerationStructureHandleNV(
            accelerationStructure,
            dataSize,
            pData,
        ), (0,), 'vkGetAccelerationStructureHandleNV'
    )

def vkCreateRayTracingPipelinesNV(
    device: Device,
    pipelineCache: VkPipelineCache,
    pCreateInfos: list[VkRayTracingPipelineCreateInfoNV],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateRayTracingPipelinesNV: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkRayTracingPipelineCreateInfoNV * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pPipelines = (VkPipeline * createInfoCount)()
    check(device.vkCreateRayTracingPipelinesNV(pipelineCache, createInfoCount, _pCreateInfos, pAllocator, _pPipelines), (0, 1000297000), 'vkCreateRayTracingPipelinesNV')
    return list(_pPipelines)

def vkCreateRayTracingPipelinesKHR(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pipelineCache: VkPipelineCache,
    pCreateInfos: list[VkRayTracingPipelineCreateInfoKHR],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateRayTracingPipelinesKHR: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkRayTracingPipelineCreateInfoKHR * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pPipelines = (VkPipeline * createInfoCount)()
    check(device.vkCreateRayTracingPipelinesKHR(deferredOperation, pipelineCache, createInfoCount, _pCreateInfos, pAllocator, _pPipelines), (0, 1000268002, 1000268003, 1000297000), 'vkCreateRayTracingPipelinesKHR')
    return list(_pPipelines)

def vkGetPhysicalDeviceCooperativeMatrixPropertiesNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceCooperativeMatrixPropertiesNV(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixPropertiesNV')
        if _count.value == 0:
            return []
        _items = (VkCooperativeMatrixPropertiesNV * _count.value)()
        if check(instance.vkGetPhysicalDeviceCooperativeMatrixPropertiesNV(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixPropertiesNV') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCmdTraceRaysIndirectKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRaygenShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    pMissShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    pHitShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    pCallableShaderBindingTable: VkStridedDeviceAddressRegionKHR,
    indirectDeviceAddress: c_uint64,
):
    device.vkCmdTraceRaysIndirectKHR(
        commandBuffer,
        pRaygenShaderBindingTable,
        pMissShaderBindingTable,
        pHitShaderBindingTable,
        pCallableShaderBindingTable,
        indirectDeviceAddress,
    )

def vkCmdTraceRaysIndirect2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    indirectDeviceAddress: c_uint64,
):
    device.vkCmdTraceRaysIndirect2KHR(
        commandBuffer,
        indirectDeviceAddress,
    )

def vkGetClusterAccelerationStructureBuildSizesNV(
    device: Device,
    pInfo: VkClusterAccelerationStructureInputInfoNV,
) -> object:
    _pSizeInfo = VkAccelerationStructureBuildSizesInfoKHR()
    device.vkGetClusterAccelerationStructureBuildSizesNV(pInfo, _pSizeInfo)
    return _pSizeInfo

def vkCmdBuildClusterAccelerationStructureIndirectNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCommandInfos: VkClusterAccelerationStructureCommandsInfoNV,
):
    device.vkCmdBuildClusterAccelerationStructureIndirectNV(
        commandBuffer,
        pCommandInfos,
    )

def vkGetDeviceAccelerationStructureCompatibilityKHR(
    device: Device,
    pVersionInfo: VkAccelerationStructureVersionInfoKHR,
) -> object:
    _pCompatibility = c_int32()
    device.vkGetDeviceAccelerationStructureCompatibilityKHR(pVersionInfo, _pCompatibility)
    return _pCompatibility.value

def vkGetRayTracingShaderGroupStackSizeKHR(
    device: Device,
    pipeline: VkPipeline,
    group: c_uint32,
    groupShader: c_int32,
) -> c_uint64:
    return device.vkGetRayTracingShaderGroupStackSizeKHR(
        pipeline,
        group,
        groupShader,
    )

def vkCmdSetRayTracingPipelineStackSizeKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineStackSize: c_uint32,
):
    device.vkCmdSetRayTracingPipelineStackSizeKHR(
        commandBuffer,
        pipelineStackSize,
    )

def vkGetImageViewHandleNVX(
    device: Device,
    pInfo: VkImageViewHandleInfoNVX,
) -> c_uint32:
    return device.vkGetImageViewHandleNVX(
        pInfo,
    )

def vkGetImageViewHandle64NVX(
    device: Device,
    pInfo: VkImageViewHandleInfoNVX,
) -> c_uint64:
    return device.vkGetImageViewHandle64NVX(
        pInfo,
    )

def vkGetImageViewAddressNVX(
    device: Device,
    imageView: VkImageView,
) -> object:
    _pProperties = VkImageViewAddressPropertiesNVX()
    _res = check(device.vkGetImageViewAddressNVX(imageView, _pProperties), (0,), 'vkGetImageViewAddressNVX')
    return _pProperties

def vkGetDeviceCombinedImageSamplerIndexNVX(
    device: Device,
    imageViewIndex: c_uint64,
    samplerIndex: c_uint64,
) -> c_uint64:
    return device.vkGetDeviceCombinedImageSamplerIndexNVX(
        imageViewIndex,
        samplerIndex,
    )

def vkGetPhysicalDeviceSurfacePresentModes2EXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pSurfaceInfo: VkPhysicalDeviceSurfaceInfo2KHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceSurfacePresentModes2EXT(physicalDevice, pSurfaceInfo, _count, None), (0, 5), 'vkGetPhysicalDeviceSurfacePresentModes2EXT')
        if _count.value == 0:
            return []
        _items = (c_int32 * _count.value)()
        if check(instance.vkGetPhysicalDeviceSurfacePresentModes2EXT(physicalDevice, pSurfaceInfo, _count, _items), (0, 5), 'vkGetPhysicalDeviceSurfacePresentModes2EXT') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDeviceGroupSurfacePresentModes2EXT(
    device: Device,
    pSurfaceInfo: VkPhysicalDeviceSurfaceInfo2KHR,
) -> object:
    _pModes = c_uint32()
    _res = check(device.vkGetDeviceGroupSurfacePresentModes2EXT(pSurfaceInfo, _pModes), (0,), 'vkGetDeviceGroupSurfacePresentModes2EXT')
    return _pModes.value

def vkAcquireFullScreenExclusiveModeEXT(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> int:
    return check(
        device.vkAcquireFullScreenExclusiveModeEXT(
            swapchain,
        ), (0,), 'vkAcquireFullScreenExclusiveModeEXT'
    )

def vkReleaseFullScreenExclusiveModeEXT(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> int:
    return check(
        device.vkReleaseFullScreenExclusiveModeEXT(
            swapchain,
        ), (0,), 'vkReleaseFullScreenExclusiveModeEXT'
    )

def vkEnumeratePhysicalDeviceQueueFamilyPerformanceQueryCountersKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    pCounterDescriptions: VkPerformanceCounterDescriptionKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumeratePhysicalDeviceQueueFamilyPerformanceQueryCountersKHR(physicalDevice, queueFamilyIndex, _count, None, pCounterDescriptions), (0, 5), 'vkEnumeratePhysicalDeviceQueueFamilyPerformanceQueryCountersKHR')
        if _count.value == 0:
            return []
        _items = (VkPerformanceCounterKHR * _count.value)()
        if check(instance.vkEnumeratePhysicalDeviceQueueFamilyPerformanceQueryCountersKHR(physicalDevice, queueFamilyIndex, _count, _items, pCounterDescriptions), (0, 5), 'vkEnumeratePhysicalDeviceQueueFamilyPerformanceQueryCountersKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceQueueFamilyPerformanceQueryPassesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pPerformanceQueryCreateInfo: VkQueryPoolPerformanceCreateInfoKHR,
) -> object:
    _pNumPasses = c_uint32()
    instance.vkGetPhysicalDeviceQueueFamilyPerformanceQueryPassesKHR(physicalDevice, pPerformanceQueryCreateInfo, _pNumPasses)
    return _pNumPasses.value

def vkAcquireProfilingLockKHR(
    device: Device,
    pInfo: VkAcquireProfilingLockInfoKHR,
) -> int:
    return check(
        device.vkAcquireProfilingLockKHR(
            pInfo,
        ), (0,), 'vkAcquireProfilingLockKHR'
    )

def vkReleaseProfilingLockKHR(
    device: Device,
):
    device.vkReleaseProfilingLockKHR(
    )

def vkGetImageDrmFormatModifierPropertiesEXT(
    device: Device,
    image: VkImage,
) -> object:
    _pProperties = VkImageDrmFormatModifierPropertiesEXT()
    _res = check(device.vkGetImageDrmFormatModifierPropertiesEXT(image, _pProperties), (0,), 'vkGetImageDrmFormatModifierPropertiesEXT')
    return _pProperties

def vkGetBufferOpaqueCaptureAddress(
    device: Device,
    pInfo: VkBufferDeviceAddressInfo,
) -> c_uint64:
    return device.vkGetBufferOpaqueCaptureAddress(
        pInfo,
    )

def vkGetBufferDeviceAddress(
    device: Device,
    pInfo: VkBufferDeviceAddressInfo,
) -> c_uint64:
    return device.vkGetBufferDeviceAddress(
        pInfo,
    )

def vkCreateHeadlessSurfaceEXT(
    instance: Instance,
    pCreateInfo: VkHeadlessSurfaceCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkSurfaceKHR:
    pSurface = VkSurfaceKHR()
    check(
        instance.vkCreateHeadlessSurfaceEXT(
            pCreateInfo,
            pAllocator,
            pSurface,
        ), (0,), 'vkCreateHeadlessSurfaceEXT'
    )
    return pSurface

def vkGetPhysicalDeviceSupportedFramebufferMixedSamplesCombinationsNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceSupportedFramebufferMixedSamplesCombinationsNV(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceSupportedFramebufferMixedSamplesCombinationsNV')
        if _count.value == 0:
            return []
        _items = (VkFramebufferMixedSamplesCombinationNV * _count.value)()
        if check(instance.vkGetPhysicalDeviceSupportedFramebufferMixedSamplesCombinationsNV(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceSupportedFramebufferMixedSamplesCombinationsNV') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkInitializePerformanceApiINTEL(
    device: Device,
    pInitializeInfo: VkInitializePerformanceApiInfoINTEL,
) -> int:
    return check(
        device.vkInitializePerformanceApiINTEL(
            pInitializeInfo,
        ), (0,), 'vkInitializePerformanceApiINTEL'
    )

def vkUninitializePerformanceApiINTEL(
    device: Device,
):
    device.vkUninitializePerformanceApiINTEL(
    )

def vkCmdSetPerformanceMarkerINTEL(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pMarkerInfo: VkPerformanceMarkerInfoINTEL,
) -> int:
    return check(
        device.vkCmdSetPerformanceMarkerINTEL(
            commandBuffer,
            pMarkerInfo,
        ), (0,), 'vkCmdSetPerformanceMarkerINTEL'
    )

def vkCmdSetPerformanceStreamMarkerINTEL(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pMarkerInfo: VkPerformanceStreamMarkerInfoINTEL,
) -> int:
    return check(
        device.vkCmdSetPerformanceStreamMarkerINTEL(
            commandBuffer,
            pMarkerInfo,
        ), (0,), 'vkCmdSetPerformanceStreamMarkerINTEL'
    )

def vkCmdSetPerformanceOverrideINTEL(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pOverrideInfo: VkPerformanceOverrideInfoINTEL,
) -> int:
    return check(
        device.vkCmdSetPerformanceOverrideINTEL(
            commandBuffer,
            pOverrideInfo,
        ), (0,), 'vkCmdSetPerformanceOverrideINTEL'
    )

def vkAcquirePerformanceConfigurationINTEL(
    device: Device,
    pAcquireInfo: VkPerformanceConfigurationAcquireInfoINTEL,
) -> VkPerformanceConfigurationINTEL:
    pConfiguration = VkPerformanceConfigurationINTEL()
    check(
        device.vkAcquirePerformanceConfigurationINTEL(
            pAcquireInfo,
            pConfiguration,
        ), (0,), 'vkAcquirePerformanceConfigurationINTEL'
    )
    return pConfiguration

def vkReleasePerformanceConfigurationINTEL(
    device: Device,
    configuration: VkPerformanceConfigurationINTEL,
) -> int:
    return check(
        device.vkReleasePerformanceConfigurationINTEL(
            configuration,
        ), (0,), 'vkReleasePerformanceConfigurationINTEL'
    )

def vkQueueSetPerformanceConfigurationINTEL(
    device: Device,
    queue: VkQueue,
    configuration: VkPerformanceConfigurationINTEL,
) -> int:
    return check(
        device.vkQueueSetPerformanceConfigurationINTEL(
            queue,
            configuration,
        ), (0,), 'vkQueueSetPerformanceConfigurationINTEL'
    )

def vkGetPerformanceParameterINTEL(
    device: Device,
    parameter: c_int32,
) -> object:
    _pValue = VkPerformanceValueINTEL()
    _res = check(device.vkGetPerformanceParameterINTEL(parameter, _pValue), (0,), 'vkGetPerformanceParameterINTEL')
    return _pValue

def vkGetDeviceMemoryOpaqueCaptureAddress(
    device: Device,
    pInfo: VkDeviceMemoryOpaqueCaptureAddressInfo,
) -> c_uint64:
    return device.vkGetDeviceMemoryOpaqueCaptureAddress(
        pInfo,
    )

def vkGetPipelineExecutablePropertiesKHR(
    device: Device,
    pPipelineInfo: VkPipelineInfoKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetPipelineExecutablePropertiesKHR(pPipelineInfo, _count, None), (0, 5), 'vkGetPipelineExecutablePropertiesKHR')
        if _count.value == 0:
            return []
        _items = (VkPipelineExecutablePropertiesKHR * _count.value)()
        if check(device.vkGetPipelineExecutablePropertiesKHR(pPipelineInfo, _count, _items), (0, 5), 'vkGetPipelineExecutablePropertiesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPipelineExecutableStatisticsKHR(
    device: Device,
    pExecutableInfo: VkPipelineExecutableInfoKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetPipelineExecutableStatisticsKHR(pExecutableInfo, _count, None), (0, 5), 'vkGetPipelineExecutableStatisticsKHR')
        if _count.value == 0:
            return []
        _items = (VkPipelineExecutableStatisticKHR * _count.value)()
        if check(device.vkGetPipelineExecutableStatisticsKHR(pExecutableInfo, _count, _items), (0, 5), 'vkGetPipelineExecutableStatisticsKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPipelineExecutableInternalRepresentationsKHR(
    device: Device,
    pExecutableInfo: VkPipelineExecutableInfoKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetPipelineExecutableInternalRepresentationsKHR(pExecutableInfo, _count, None), (0, 5), 'vkGetPipelineExecutableInternalRepresentationsKHR')
        if _count.value == 0:
            return []
        _items = (VkPipelineExecutableInternalRepresentationKHR * _count.value)()
        if check(device.vkGetPipelineExecutableInternalRepresentationsKHR(pExecutableInfo, _count, _items), (0, 5), 'vkGetPipelineExecutableInternalRepresentationsKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCmdSetLineStipple(
    device: Device,
    commandBuffer: VkCommandBuffer,
    lineStippleFactor: c_uint32,
    lineStipplePattern: c_uint16,
):
    device.vkCmdSetLineStipple(
        commandBuffer,
        lineStippleFactor,
        lineStipplePattern,
    )

def vkGetFaultData(
    device: Device,
    faultQueryBehavior: c_int32,
    pUnrecordedFaults: c_uint32,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetFaultData(faultQueryBehavior, pUnrecordedFaults, _count, None), (0, 5), 'vkGetFaultData')
        if _count.value == 0:
            return []
        _items = (VkFaultData * _count.value)()
        if check(device.vkGetFaultData(faultQueryBehavior, pUnrecordedFaults, _count, _items), (0, 5), 'vkGetFaultData') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceToolProperties(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceToolProperties(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceToolProperties')
        if _count.value == 0:
            return []
        _items = (VkPhysicalDeviceToolProperties * _count.value)()
        if check(instance.vkGetPhysicalDeviceToolProperties(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceToolProperties') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateAccelerationStructureKHR(
    device: Device,
    pCreateInfo: VkAccelerationStructureCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkAccelerationStructureKHR:
    pAccelerationStructure = VkAccelerationStructureKHR()
    check(
        device.vkCreateAccelerationStructureKHR(
            pCreateInfo,
            pAllocator,
            pAccelerationStructure,
        ), (0,), 'vkCreateAccelerationStructureKHR'
    )
    return pAccelerationStructure

def vkCmdBuildAccelerationStructuresKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfos: list[VkAccelerationStructureBuildGeometryInfoKHR],
    ppBuildRangeInfos: VkAccelerationStructureBuildRangeInfoKHR,
):
    _lens = {len(a) for a in (pInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBuildAccelerationStructuresKHR: pInfos must have the same length')
    infoCount = _lens.pop() if _lens else 0
    _pInfos = (VkAccelerationStructureBuildGeometryInfoKHR * infoCount)(*pInfos) if pInfos is not None else None
    device.vkCmdBuildAccelerationStructuresKHR(commandBuffer, infoCount, _pInfos, ppBuildRangeInfos)

def vkCmdBuildAccelerationStructuresIndirectKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfos: list[VkAccelerationStructureBuildGeometryInfoKHR],
    pIndirectDeviceAddresses: list[c_uint64],
    pIndirectStrides: list[c_uint32],
    ppMaxPrimitiveCounts: c_uint32,
):
    _lens = {len(a) for a in (pInfos, pIndirectDeviceAddresses, pIndirectStrides,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBuildAccelerationStructuresIndirectKHR: pInfos, pIndirectDeviceAddresses, pIndirectStrides must have the same length')
    infoCount = _lens.pop() if _lens else 0
    _pInfos = (VkAccelerationStructureBuildGeometryInfoKHR * infoCount)(*pInfos) if pInfos is not None else None
    _pIndirectDeviceAddresses = (c_uint64 * infoCount)(*pIndirectDeviceAddresses) if pIndirectDeviceAddresses is not None else None
    _pIndirectStrides = (c_uint32 * infoCount)(*pIndirectStrides) if pIndirectStrides is not None else None
    device.vkCmdBuildAccelerationStructuresIndirectKHR(commandBuffer, infoCount, _pInfos, _pIndirectDeviceAddresses, _pIndirectStrides, ppMaxPrimitiveCounts)

def vkBuildAccelerationStructuresKHR(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfos: list[VkAccelerationStructureBuildGeometryInfoKHR],
    ppBuildRangeInfos: VkAccelerationStructureBuildRangeInfoKHR,
) -> int:
    _lens = {len(a) for a in (pInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBuildAccelerationStructuresKHR: pInfos must have the same length')
    infoCount = _lens.pop() if _lens else 0
    _pInfos = (VkAccelerationStructureBuildGeometryInfoKHR * infoCount)(*pInfos) if pInfos is not None else None
    return check(device.vkBuildAccelerationStructuresKHR(deferredOperation, infoCount, _pInfos, ppBuildRangeInfos), (0, 1000268002, 1000268003), 'vkBuildAccelerationStructuresKHR')

def vkGetAccelerationStructureDeviceAddressKHR(
    device: Device,
    pInfo: VkAccelerationStructureDeviceAddressInfoKHR,
) -> c_uint64:
    return device.vkGetAccelerationStructureDeviceAddressKHR(
        pInfo,
    )

def vkCreateDeferredOperationKHR(
    device: Device,
    pAllocator: VkAllocationCallbacks,
) -> VkDeferredOperationKHR:
    pDeferredOperation = VkDeferredOperationKHR()
    check(
        device.vkCreateDeferredOperationKHR(
            pAllocator,
            pDeferredOperation,
        ), (0,), 'vkCreateDeferredOperationKHR'
    )
    return pDeferredOperation

def vkDestroyDeferredOperationKHR(
    device: Device,
    operation: VkDeferredOperationKHR,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyDeferredOperationKHR(
        operation,
        pAllocator,
    )

def vkGetDeferredOperationMaxConcurrencyKHR(
    device: Device,
    operation: VkDeferredOperationKHR,
) -> c_uint32:
    return device.vkGetDeferredOperationMaxConcurrencyKHR(
        operation,
    )

def vkGetDeferredOperationResultKHR(
    device: Device,
    operation: VkDeferredOperationKHR,
) -> int:
    return check(
        device.vkGetDeferredOperationResultKHR(
            operation,
        ), (0, 1), 'vkGetDeferredOperationResultKHR'
    )

def vkDeferredOperationJoinKHR(
    device: Device,
    operation: VkDeferredOperationKHR,
) -> int:
    return check(
        device.vkDeferredOperationJoinKHR(
            operation,
        ), (0, 1000268001, 1000268000), 'vkDeferredOperationJoinKHR'
    )

def vkGetPipelineIndirectMemoryRequirementsNV(
    device: Device,
    pCreateInfo: VkComputePipelineCreateInfo,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetPipelineIndirectMemoryRequirementsNV(pCreateInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkGetPipelineIndirectDeviceAddressNV(
    device: Device,
    pInfo: VkPipelineIndirectDeviceAddressInfoNV,
) -> c_uint64:
    return device.vkGetPipelineIndirectDeviceAddressNV(
        pInfo,
    )

def vkAntiLagUpdateAMD(
    device: Device,
    pData: VkAntiLagDataAMD,
):
    device.vkAntiLagUpdateAMD(
        pData,
    )

def vkCmdSetCullMode(
    device: Device,
    commandBuffer: VkCommandBuffer,
    cullMode: c_uint32,
):
    device.vkCmdSetCullMode(
        commandBuffer,
        cullMode,
    )

def vkCmdSetFrontFace(
    device: Device,
    commandBuffer: VkCommandBuffer,
    frontFace: c_int32,
):
    device.vkCmdSetFrontFace(
        commandBuffer,
        frontFace,
    )

def vkCmdSetPrimitiveTopology(
    device: Device,
    commandBuffer: VkCommandBuffer,
    primitiveTopology: c_int32,
):
    device.vkCmdSetPrimitiveTopology(
        commandBuffer,
        primitiveTopology,
    )

def vkCmdSetViewportWithCount(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pViewports: list[VkViewport],
):
    _lens = {len(a) for a in (pViewports,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetViewportWithCount: pViewports must have the same length')
    viewportCount = _lens.pop() if _lens else 0
    _pViewports = (VkViewport * viewportCount)(*pViewports) if pViewports is not None else None
    device.vkCmdSetViewportWithCount(commandBuffer, viewportCount, _pViewports)

def vkCmdSetScissorWithCount(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pScissors: list[VkRect2D],
):
    _lens = {len(a) for a in (pScissors,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetScissorWithCount: pScissors must have the same length')
    scissorCount = _lens.pop() if _lens else 0
    _pScissors = (VkRect2D * scissorCount)(*pScissors) if pScissors is not None else None
    device.vkCmdSetScissorWithCount(commandBuffer, scissorCount, _pScissors)

def vkCmdBindIndexBuffer2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    buffer: VkBuffer,
    offset: c_uint64,
    size: c_uint64,
    indexType: c_int32,
):
    device.vkCmdBindIndexBuffer2(
        commandBuffer,
        buffer,
        offset,
        size,
        indexType,
    )

def vkCmdBindVertexBuffers2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstBinding: c_uint32,
    pBuffers: list[VkBuffer],
    pOffsets: list[c_uint64],
    pSizes: list[c_uint64],
    pStrides: list[c_uint64],
):
    _lens = {len(a) for a in (pBuffers, pOffsets, pSizes, pStrides,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindVertexBuffers2: pBuffers, pOffsets, pSizes, pStrides must have the same length')
    bindingCount = _lens.pop() if _lens else 0
    _pBuffers = (VkBuffer * bindingCount)(*pBuffers) if pBuffers is not None else None
    _pOffsets = (c_uint64 * bindingCount)(*pOffsets) if pOffsets is not None else None
    _pSizes = (c_uint64 * bindingCount)(*pSizes) if pSizes is not None else None
    _pStrides = (c_uint64 * bindingCount)(*pStrides) if pStrides is not None else None
    device.vkCmdBindVertexBuffers2(commandBuffer, firstBinding, bindingCount, _pBuffers, _pOffsets, _pSizes, _pStrides)

def vkCmdSetDepthTestEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthTestEnable: c_uint32,
):
    device.vkCmdSetDepthTestEnable(
        commandBuffer,
        depthTestEnable,
    )

def vkCmdSetDepthWriteEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthWriteEnable: c_uint32,
):
    device.vkCmdSetDepthWriteEnable(
        commandBuffer,
        depthWriteEnable,
    )

def vkCmdSetDepthCompareOp(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthCompareOp: c_int32,
):
    device.vkCmdSetDepthCompareOp(
        commandBuffer,
        depthCompareOp,
    )

def vkCmdSetDepthBoundsTestEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthBoundsTestEnable: c_uint32,
):
    device.vkCmdSetDepthBoundsTestEnable(
        commandBuffer,
        depthBoundsTestEnable,
    )

def vkCmdSetStencilTestEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    stencilTestEnable: c_uint32,
):
    device.vkCmdSetStencilTestEnable(
        commandBuffer,
        stencilTestEnable,
    )

def vkCmdSetStencilOp(
    device: Device,
    commandBuffer: VkCommandBuffer,
    faceMask: c_uint32,
    failOp: c_int32,
    passOp: c_int32,
    depthFailOp: c_int32,
    compareOp: c_int32,
):
    device.vkCmdSetStencilOp(
        commandBuffer,
        faceMask,
        failOp,
        passOp,
        depthFailOp,
        compareOp,
    )

def vkCmdSetPatchControlPointsEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    patchControlPoints: c_uint32,
):
    device.vkCmdSetPatchControlPointsEXT(
        commandBuffer,
        patchControlPoints,
    )

def vkCmdSetRasterizerDiscardEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    rasterizerDiscardEnable: c_uint32,
):
    device.vkCmdSetRasterizerDiscardEnable(
        commandBuffer,
        rasterizerDiscardEnable,
    )

def vkCmdSetDepthBiasEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthBiasEnable: c_uint32,
):
    device.vkCmdSetDepthBiasEnable(
        commandBuffer,
        depthBiasEnable,
    )

def vkCmdSetLogicOpEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    logicOp: c_int32,
):
    device.vkCmdSetLogicOpEXT(
        commandBuffer,
        logicOp,
    )

def vkCmdSetPrimitiveRestartEnable(
    device: Device,
    commandBuffer: VkCommandBuffer,
    primitiveRestartEnable: c_uint32,
):
    device.vkCmdSetPrimitiveRestartEnable(
        commandBuffer,
        primitiveRestartEnable,
    )

def vkCmdSetTessellationDomainOriginEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    domainOrigin: c_int32,
):
    device.vkCmdSetTessellationDomainOriginEXT(
        commandBuffer,
        domainOrigin,
    )

def vkCmdSetDepthClampEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthClampEnable: c_uint32,
):
    device.vkCmdSetDepthClampEnableEXT(
        commandBuffer,
        depthClampEnable,
    )

def vkCmdSetPolygonModeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    polygonMode: c_int32,
):
    device.vkCmdSetPolygonModeEXT(
        commandBuffer,
        polygonMode,
    )

def vkCmdSetRasterizationSamplesEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    rasterizationSamples: c_int32,
):
    device.vkCmdSetRasterizationSamplesEXT(
        commandBuffer,
        rasterizationSamples,
    )

def vkCmdSetSampleMaskEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    samples: c_int32,
    pSampleMask: c_uint32,
):
    device.vkCmdSetSampleMaskEXT(
        commandBuffer,
        samples,
        pSampleMask,
    )

def vkCmdSetAlphaToCoverageEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    alphaToCoverageEnable: c_uint32,
):
    device.vkCmdSetAlphaToCoverageEnableEXT(
        commandBuffer,
        alphaToCoverageEnable,
    )

def vkCmdSetAlphaToOneEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    alphaToOneEnable: c_uint32,
):
    device.vkCmdSetAlphaToOneEnableEXT(
        commandBuffer,
        alphaToOneEnable,
    )

def vkCmdSetLogicOpEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    logicOpEnable: c_uint32,
):
    device.vkCmdSetLogicOpEnableEXT(
        commandBuffer,
        logicOpEnable,
    )

def vkCmdSetColorBlendEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstAttachment: c_uint32,
    pColorBlendEnables: list[c_uint32],
):
    _lens = {len(a) for a in (pColorBlendEnables,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetColorBlendEnableEXT: pColorBlendEnables must have the same length')
    attachmentCount = _lens.pop() if _lens else 0
    _pColorBlendEnables = (c_uint32 * attachmentCount)(*pColorBlendEnables) if pColorBlendEnables is not None else None
    device.vkCmdSetColorBlendEnableEXT(commandBuffer, firstAttachment, attachmentCount, _pColorBlendEnables)

def vkCmdSetColorBlendEquationEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstAttachment: c_uint32,
    pColorBlendEquations: list[VkColorBlendEquationEXT],
):
    _lens = {len(a) for a in (pColorBlendEquations,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetColorBlendEquationEXT: pColorBlendEquations must have the same length')
    attachmentCount = _lens.pop() if _lens else 0
    _pColorBlendEquations = (VkColorBlendEquationEXT * attachmentCount)(*pColorBlendEquations) if pColorBlendEquations is not None else None
    device.vkCmdSetColorBlendEquationEXT(commandBuffer, firstAttachment, attachmentCount, _pColorBlendEquations)

def vkCmdSetColorWriteMaskEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstAttachment: c_uint32,
    pColorWriteMasks: list[c_uint32],
):
    _lens = {len(a) for a in (pColorWriteMasks,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetColorWriteMaskEXT: pColorWriteMasks must have the same length')
    attachmentCount = _lens.pop() if _lens else 0
    _pColorWriteMasks = (c_uint32 * attachmentCount)(*pColorWriteMasks) if pColorWriteMasks is not None else None
    device.vkCmdSetColorWriteMaskEXT(commandBuffer, firstAttachment, attachmentCount, _pColorWriteMasks)

def vkCmdSetRasterizationStreamEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    rasterizationStream: c_uint32,
):
    device.vkCmdSetRasterizationStreamEXT(
        commandBuffer,
        rasterizationStream,
    )

def vkCmdSetConservativeRasterizationModeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    conservativeRasterizationMode: c_int32,
):
    device.vkCmdSetConservativeRasterizationModeEXT(
        commandBuffer,
        conservativeRasterizationMode,
    )

def vkCmdSetExtraPrimitiveOverestimationSizeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    extraPrimitiveOverestimationSize: c_float,
):
    device.vkCmdSetExtraPrimitiveOverestimationSizeEXT(
        commandBuffer,
        extraPrimitiveOverestimationSize,
    )

def vkCmdSetDepthClipEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthClipEnable: c_uint32,
):
    device.vkCmdSetDepthClipEnableEXT(
        commandBuffer,
        depthClipEnable,
    )

def vkCmdSetSampleLocationsEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    sampleLocationsEnable: c_uint32,
):
    device.vkCmdSetSampleLocationsEnableEXT(
        commandBuffer,
        sampleLocationsEnable,
    )

def vkCmdSetColorBlendAdvancedEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstAttachment: c_uint32,
    pColorBlendAdvanced: list[VkColorBlendAdvancedEXT],
):
    _lens = {len(a) for a in (pColorBlendAdvanced,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetColorBlendAdvancedEXT: pColorBlendAdvanced must have the same length')
    attachmentCount = _lens.pop() if _lens else 0
    _pColorBlendAdvanced = (VkColorBlendAdvancedEXT * attachmentCount)(*pColorBlendAdvanced) if pColorBlendAdvanced is not None else None
    device.vkCmdSetColorBlendAdvancedEXT(commandBuffer, firstAttachment, attachmentCount, _pColorBlendAdvanced)

def vkCmdSetProvokingVertexModeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    provokingVertexMode: c_int32,
):
    device.vkCmdSetProvokingVertexModeEXT(
        commandBuffer,
        provokingVertexMode,
    )

def vkCmdSetLineRasterizationModeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    lineRasterizationMode: c_int32,
):
    device.vkCmdSetLineRasterizationModeEXT(
        commandBuffer,
        lineRasterizationMode,
    )

def vkCmdSetLineStippleEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    stippledLineEnable: c_uint32,
):
    device.vkCmdSetLineStippleEnableEXT(
        commandBuffer,
        stippledLineEnable,
    )

def vkCmdSetDepthClipNegativeOneToOneEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    negativeOneToOne: c_uint32,
):
    device.vkCmdSetDepthClipNegativeOneToOneEXT(
        commandBuffer,
        negativeOneToOne,
    )

def vkCmdSetViewportWScalingEnableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    viewportWScalingEnable: c_uint32,
):
    device.vkCmdSetViewportWScalingEnableNV(
        commandBuffer,
        viewportWScalingEnable,
    )

def vkCmdSetViewportSwizzleNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstViewport: c_uint32,
    pViewportSwizzles: list[VkViewportSwizzleNV],
):
    _lens = {len(a) for a in (pViewportSwizzles,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetViewportSwizzleNV: pViewportSwizzles must have the same length')
    viewportCount = _lens.pop() if _lens else 0
    _pViewportSwizzles = (VkViewportSwizzleNV * viewportCount)(*pViewportSwizzles) if pViewportSwizzles is not None else None
    device.vkCmdSetViewportSwizzleNV(commandBuffer, firstViewport, viewportCount, _pViewportSwizzles)

def vkCmdSetCoverageToColorEnableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    coverageToColorEnable: c_uint32,
):
    device.vkCmdSetCoverageToColorEnableNV(
        commandBuffer,
        coverageToColorEnable,
    )

def vkCmdSetCoverageToColorLocationNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    coverageToColorLocation: c_uint32,
):
    device.vkCmdSetCoverageToColorLocationNV(
        commandBuffer,
        coverageToColorLocation,
    )

def vkCmdSetCoverageModulationModeNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    coverageModulationMode: c_int32,
):
    device.vkCmdSetCoverageModulationModeNV(
        commandBuffer,
        coverageModulationMode,
    )

def vkCmdSetCoverageModulationTableEnableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    coverageModulationTableEnable: c_uint32,
):
    device.vkCmdSetCoverageModulationTableEnableNV(
        commandBuffer,
        coverageModulationTableEnable,
    )

def vkCmdSetCoverageModulationTableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCoverageModulationTable: list[c_float],
):
    _lens = {len(a) for a in (pCoverageModulationTable,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetCoverageModulationTableNV: pCoverageModulationTable must have the same length')
    coverageModulationTableCount = _lens.pop() if _lens else 0
    _pCoverageModulationTable = (c_float * coverageModulationTableCount)(*pCoverageModulationTable) if pCoverageModulationTable is not None else None
    device.vkCmdSetCoverageModulationTableNV(commandBuffer, coverageModulationTableCount, _pCoverageModulationTable)

def vkCmdSetShadingRateImageEnableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    shadingRateImageEnable: c_uint32,
):
    device.vkCmdSetShadingRateImageEnableNV(
        commandBuffer,
        shadingRateImageEnable,
    )

def vkCmdSetCoverageReductionModeNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    coverageReductionMode: c_int32,
):
    device.vkCmdSetCoverageReductionModeNV(
        commandBuffer,
        coverageReductionMode,
    )

def vkCmdSetRepresentativeFragmentTestEnableNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    representativeFragmentTestEnable: c_uint32,
):
    device.vkCmdSetRepresentativeFragmentTestEnableNV(
        commandBuffer,
        representativeFragmentTestEnable,
    )

def vkCreatePrivateDataSlot(
    device: Device,
    pCreateInfo: VkPrivateDataSlotCreateInfo,
    pAllocator: VkAllocationCallbacks,
) -> VkPrivateDataSlot:
    pPrivateDataSlot = VkPrivateDataSlot()
    check(
        device.vkCreatePrivateDataSlot(
            pCreateInfo,
            pAllocator,
            pPrivateDataSlot,
        ), (0,), 'vkCreatePrivateDataSlot'
    )
    return pPrivateDataSlot

def vkDestroyPrivateDataSlot(
    device: Device,
    privateDataSlot: VkPrivateDataSlot,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyPrivateDataSlot(
        privateDataSlot,
        pAllocator,
    )

def vkSetPrivateData(
    device: Device,
    objectType: c_int32,
    objectHandle: c_uint64,
    privateDataSlot: VkPrivateDataSlot,
    data: c_uint64,
) -> int:
    return check(
        device.vkSetPrivateData(
            objectType,
            objectHandle,
            privateDataSlot,
            data,
        ), (0,), 'vkSetPrivateData'
    )

def vkGetPrivateData(
    device: Device,
    objectType: c_int32,
    objectHandle: c_uint64,
    privateDataSlot: VkPrivateDataSlot,
) -> object:
    _pData = c_uint64()
    device.vkGetPrivateData(objectType, objectHandle, privateDataSlot, _pData)
    return _pData.value

def vkCmdCopyBuffer2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyBufferInfo: VkCopyBufferInfo2,
):
    device.vkCmdCopyBuffer2(
        commandBuffer,
        pCopyBufferInfo,
    )

def vkCmdCopyImage2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyImageInfo: VkCopyImageInfo2,
):
    device.vkCmdCopyImage2(
        commandBuffer,
        pCopyImageInfo,
    )

def vkCmdBlitImage2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBlitImageInfo: VkBlitImageInfo2,
):
    device.vkCmdBlitImage2(
        commandBuffer,
        pBlitImageInfo,
    )

def vkCmdCopyBufferToImage2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyBufferToImageInfo: VkCopyBufferToImageInfo2,
):
    device.vkCmdCopyBufferToImage2(
        commandBuffer,
        pCopyBufferToImageInfo,
    )

def vkCmdCopyImageToBuffer2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyImageToBufferInfo: VkCopyImageToBufferInfo2,
):
    device.vkCmdCopyImageToBuffer2(
        commandBuffer,
        pCopyImageToBufferInfo,
    )

def vkCmdResolveImage2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pResolveImageInfo: VkResolveImageInfo2,
):
    device.vkCmdResolveImage2(
        commandBuffer,
        pResolveImageInfo,
    )

def vkCmdRefreshObjectsKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRefreshObjects: VkRefreshObjectListKHR,
):
    device.vkCmdRefreshObjectsKHR(
        commandBuffer,
        pRefreshObjects,
    )

def vkGetPhysicalDeviceRefreshableObjectTypesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceRefreshableObjectTypesKHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceRefreshableObjectTypesKHR')
        if _count.value == 0:
            return []
        _items = (c_int32 * _count.value)()
        if check(instance.vkGetPhysicalDeviceRefreshableObjectTypesKHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceRefreshableObjectTypesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCmdSetFragmentShadingRateKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pFragmentSize: VkExtent2D,
    combinerOps: c_int32,
):
    device.vkCmdSetFragmentShadingRateKHR(
        commandBuffer,
        pFragmentSize,
        combinerOps,
    )

def vkGetPhysicalDeviceFragmentShadingRatesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceFragmentShadingRatesKHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceFragmentShadingRatesKHR')
        if _count.value == 0:
            return []
        _items = (VkPhysicalDeviceFragmentShadingRateKHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceFragmentShadingRatesKHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceFragmentShadingRatesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCmdSetFragmentShadingRateEnumNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    shadingRate: c_int32,
    combinerOps: c_int32,
):
    device.vkCmdSetFragmentShadingRateEnumNV(
        commandBuffer,
        shadingRate,
        combinerOps,
    )

def vkGetAccelerationStructureBuildSizesKHR(
    device: Device,
    buildType: c_int32,
    pBuildInfo: VkAccelerationStructureBuildGeometryInfoKHR,
    pMaxPrimitiveCounts: c_uint32,
) -> object:
    _pSizeInfo = VkAccelerationStructureBuildSizesInfoKHR()
    device.vkGetAccelerationStructureBuildSizesKHR(buildType, pBuildInfo, pMaxPrimitiveCounts, _pSizeInfo)
    return _pSizeInfo

def vkCmdSetVertexInputEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pVertexBindingDescriptions: list[VkVertexInputBindingDescription2EXT],
    pVertexAttributeDescriptions: list[VkVertexInputAttributeDescription2EXT],
):
    _lens = {len(a) for a in (pVertexBindingDescriptions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetVertexInputEXT: pVertexBindingDescriptions must have the same length')
    vertexBindingDescriptionCount = _lens.pop() if _lens else 0
    _pVertexBindingDescriptions = (VkVertexInputBindingDescription2EXT * vertexBindingDescriptionCount)(*pVertexBindingDescriptions) if pVertexBindingDescriptions is not None else None
    _lens = {len(a) for a in (pVertexAttributeDescriptions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetVertexInputEXT: pVertexAttributeDescriptions must have the same length')
    vertexAttributeDescriptionCount = _lens.pop() if _lens else 0
    _pVertexAttributeDescriptions = (VkVertexInputAttributeDescription2EXT * vertexAttributeDescriptionCount)(*pVertexAttributeDescriptions) if pVertexAttributeDescriptions is not None else None
    device.vkCmdSetVertexInputEXT(commandBuffer, vertexBindingDescriptionCount, _pVertexBindingDescriptions, vertexAttributeDescriptionCount, _pVertexAttributeDescriptions)

def vkCmdSetColorWriteEnableEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pColorWriteEnables: list[c_uint32],
):
    _lens = {len(a) for a in (pColorWriteEnables,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetColorWriteEnableEXT: pColorWriteEnables must have the same length')
    attachmentCount = _lens.pop() if _lens else 0
    _pColorWriteEnables = (c_uint32 * attachmentCount)(*pColorWriteEnables) if pColorWriteEnables is not None else None
    device.vkCmdSetColorWriteEnableEXT(commandBuffer, attachmentCount, _pColorWriteEnables)

def vkCmdSetEvent2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    event: VkEvent,
    pDependencyInfo: VkDependencyInfo,
):
    device.vkCmdSetEvent2(
        commandBuffer,
        event,
        pDependencyInfo,
    )

def vkCmdResetEvent2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    event: VkEvent,
    stageMask: c_uint64,
):
    device.vkCmdResetEvent2(
        commandBuffer,
        event,
        stageMask,
    )

def vkCmdWaitEvents2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pEvents: list[VkEvent],
    pDependencyInfos: list[VkDependencyInfo],
):
    _lens = {len(a) for a in (pEvents, pDependencyInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWaitEvents2: pEvents, pDependencyInfos must have the same length')
    eventCount = _lens.pop() if _lens else 0
    _pEvents = (VkEvent * eventCount)(*pEvents) if pEvents is not None else None
    _pDependencyInfos = (VkDependencyInfo * eventCount)(*pDependencyInfos) if pDependencyInfos is not None else None
    device.vkCmdWaitEvents2(commandBuffer, eventCount, _pEvents, _pDependencyInfos)

def vkCmdPipelineBarrier2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDependencyInfo: VkDependencyInfo,
):
    device.vkCmdPipelineBarrier2(
        commandBuffer,
        pDependencyInfo,
    )

def vkQueueSubmit2(
    device: Device,
    queue: VkQueue,
    pSubmits: list[VkSubmitInfo2],
    fence: VkFence,
) -> int:
    _lens = {len(a) for a in (pSubmits,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkQueueSubmit2: pSubmits must have the same length')
    submitCount = _lens.pop() if _lens else 0
    _pSubmits = (VkSubmitInfo2 * submitCount)(*pSubmits) if pSubmits is not None else None
    return check(device.vkQueueSubmit2(queue, submitCount, _pSubmits, fence), (0,), 'vkQueueSubmit2')

def vkCmdWriteTimestamp2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    stage: c_uint64,
    queryPool: VkQueryPool,
    query: c_uint32,
):
    device.vkCmdWriteTimestamp2(
        commandBuffer,
        stage,
        queryPool,
        query,
    )

def vkCmdWriteBufferMarker2AMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    stage: c_uint64,
    dstBuffer: VkBuffer,
    dstOffset: c_uint64,
    marker: c_uint32,
):
    device.vkCmdWriteBufferMarker2AMD(
        commandBuffer,
        stage,
        dstBuffer,
        dstOffset,
        marker,
    )

def vkGetQueueCheckpointData2NV(
    device: Device,
    queue: VkQueue,
) -> list:
    _count = c_uint32(0)
    device.vkGetQueueCheckpointData2NV(queue, _count, None)
    if _count.value == 0:
        return []
    _items = (VkCheckpointData2NV * _count.value)()
    device.vkGetQueueCheckpointData2NV(queue, _count, _items)
    return list(_items)[:_count.value]

def vkCopyMemoryToImage(
    device: Device,
    pCopyMemoryToImageInfo: VkCopyMemoryToImageInfo,
) -> int:
    return check(
        device.vkCopyMemoryToImage(
            pCopyMemoryToImageInfo,
        ), (0,), 'vkCopyMemoryToImage'
    )

def vkCopyImageToMemory(
    device: Device,
    pCopyImageToMemoryInfo: VkCopyImageToMemoryInfo,
) -> int:
    return check(
        device.vkCopyImageToMemory(
            pCopyImageToMemoryInfo,
        ), (0,), 'vkCopyImageToMemory'
    )

def vkCopyImageToImage(
    device: Device,
    pCopyImageToImageInfo: VkCopyImageToImageInfo,
) -> int:
    return check(
        device.vkCopyImageToImage(
            pCopyImageToImageInfo,
        ), (0,), 'vkCopyImageToImage'
    )

def vkTransitionImageLayout(
    device: Device,
    pTransitions: list[VkHostImageLayoutTransitionInfo],
) -> int:
    _lens = {len(a) for a in (pTransitions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkTransitionImageLayout: pTransitions must have the same length')
    transitionCount = _lens.pop() if _lens else 0
    _pTransitions = (VkHostImageLayoutTransitionInfo * transitionCount)(*pTransitions) if pTransitions is not None else None
    return check(device.vkTransitionImageLayout(transitionCount, _pTransitions), (0,), 'vkTransitionImageLayout')

def vkGetCommandPoolMemoryConsumption(
    device: Device,
    commandPool: VkCommandPool,
    commandBuffer: VkCommandBuffer,
) -> object:
    _pConsumption = VkCommandPoolMemoryConsumption()
    device.vkGetCommandPoolMemoryConsumption(commandPool, commandBuffer, _pConsumption)
    return _pConsumption

def vkGetPhysicalDeviceVideoCapabilitiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pVideoProfile: VkVideoProfileInfoKHR,
) -> object:
    _pCapabilities = VkVideoCapabilitiesKHR()
    _res = check(instance.vkGetPhysicalDeviceVideoCapabilitiesKHR(physicalDevice, pVideoProfile, _pCapabilities), (0,), 'vkGetPhysicalDeviceVideoCapabilitiesKHR')
    return _pCapabilities

def vkGetPhysicalDeviceVideoFormatPropertiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pVideoFormatInfo: VkPhysicalDeviceVideoFormatInfoKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceVideoFormatPropertiesKHR(physicalDevice, pVideoFormatInfo, _count, None), (0, 5), 'vkGetPhysicalDeviceVideoFormatPropertiesKHR')
        if _count.value == 0:
            return []
        _items = (VkVideoFormatPropertiesKHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceVideoFormatPropertiesKHR(physicalDevice, pVideoFormatInfo, _count, _items), (0, 5), 'vkGetPhysicalDeviceVideoFormatPropertiesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceVideoEncodeQualityLevelPropertiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pQualityLevelInfo: VkPhysicalDeviceVideoEncodeQualityLevelInfoKHR,
) -> object:
    _pQualityLevelProperties = VkVideoEncodeQualityLevelPropertiesKHR()
    _res = check(instance.vkGetPhysicalDeviceVideoEncodeQualityLevelPropertiesKHR(physicalDevice, pQualityLevelInfo, _pQualityLevelProperties), (0,), 'vkGetPhysicalDeviceVideoEncodeQualityLevelPropertiesKHR')
    return _pQualityLevelProperties

def vkCreateVideoSessionKHR(
    device: Device,
    pCreateInfo: VkVideoSessionCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkVideoSessionKHR:
    pVideoSession = VkVideoSessionKHR()
    check(
        device.vkCreateVideoSessionKHR(
            pCreateInfo,
            pAllocator,
            pVideoSession,
        ), (0,), 'vkCreateVideoSessionKHR'
    )
    return pVideoSession

def vkDestroyVideoSessionKHR(
    device: Device,
    videoSession: VkVideoSessionKHR,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyVideoSessionKHR(
        videoSession,
        pAllocator,
    )

def vkCreateVideoSessionParametersKHR(
    device: Device,
    pCreateInfo: VkVideoSessionParametersCreateInfoKHR,
    pAllocator: VkAllocationCallbacks,
) -> VkVideoSessionParametersKHR:
    pVideoSessionParameters = VkVideoSessionParametersKHR()
    check(
        device.vkCreateVideoSessionParametersKHR(
            pCreateInfo,
            pAllocator,
            pVideoSessionParameters,
        ), (0,), 'vkCreateVideoSessionParametersKHR'
    )
    return pVideoSessionParameters

def vkUpdateVideoSessionParametersKHR(
    device: Device,
    videoSessionParameters: VkVideoSessionParametersKHR,
    pUpdateInfo: VkVideoSessionParametersUpdateInfoKHR,
) -> int:
    return check(
        device.vkUpdateVideoSessionParametersKHR(
            videoSessionParameters,
            pUpdateInfo,
        ), (0,), 'vkUpdateVideoSessionParametersKHR'
    )

def vkGetEncodedVideoSessionParametersKHR(
    device: Device,
    pVideoSessionParametersInfo: VkVideoEncodeSessionParametersGetInfoKHR,
    pDataSize: c_size_t,
    pData: c_void_p,
) -> object:
    _pFeedbackInfo = VkVideoEncodeSessionParametersFeedbackInfoKHR()
    _res = check(device.vkGetEncodedVideoSessionParametersKHR(pVideoSessionParametersInfo, _pFeedbackInfo, pDataSize, pData), (0, 5), 'vkGetEncodedVideoSessionParametersKHR')
    return (_pFeedbackInfo, _res)

def vkDestroyVideoSessionParametersKHR(
    device: Device,
    videoSessionParameters: VkVideoSessionParametersKHR,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyVideoSessionParametersKHR(
        videoSessionParameters,
        pAllocator,
    )

def vkGetVideoSessionMemoryRequirementsKHR(
    device: Device,
    videoSession: VkVideoSessionKHR,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetVideoSessionMemoryRequirementsKHR(videoSession, _count, None), (0, 5), 'vkGetVideoSessionMemoryRequirementsKHR')
        if _count.value == 0:
            return []
        _items = (VkVideoSessionMemoryRequirementsKHR * _count.value)()
        if check(device.vkGetVideoSessionMemoryRequirementsKHR(videoSession, _count, _items), (0, 5), 'vkGetVideoSessionMemoryRequirementsKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkBindVideoSessionMemoryKHR(
    device: Device,
    videoSession: VkVideoSessionKHR,
    pBindSessionMemoryInfos: list[VkBindVideoSessionMemoryInfoKHR],
) -> int:
    _lens = {len(a) for a in (pBindSessionMemoryInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBindVideoSessionMemoryKHR: pBindSessionMemoryInfos must have the same length')
    bindSessionMemoryInfoCount = _lens.pop() if _lens else 0
    _pBindSessionMemoryInfos = (VkBindVideoSessionMemoryInfoKHR * bindSessionMemoryInfoCount)(*pBindSessionMemoryInfos) if pBindSessionMemoryInfos is not None else None
    return check(device.vkBindVideoSessionMemoryKHR(videoSession, bindSessionMemoryInfoCount, _pBindSessionMemoryInfos), (0,), 'vkBindVideoSessionMemoryKHR')

def vkCmdDecodeVideoKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDecodeInfo: VkVideoDecodeInfoKHR,
):
    device.vkCmdDecodeVideoKHR(
        commandBuffer,
        pDecodeInfo,
    )

def vkCmdBeginVideoCodingKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBeginInfo: VkVideoBeginCodingInfoKHR,
):
    device.vkCmdBeginVideoCodingKHR(
        commandBuffer,
        pBeginInfo,
    )

def vkCmdControlVideoCodingKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCodingControlInfo: VkVideoCodingControlInfoKHR,
):
    device.vkCmdControlVideoCodingKHR(
        commandBuffer,
        pCodingControlInfo,
    )

def vkCmdEndVideoCodingKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pEndCodingInfo: VkVideoEndCodingInfoKHR,
):
    device.vkCmdEndVideoCodingKHR(
        commandBuffer,
        pEndCodingInfo,
    )

def vkCmdEncodeVideoKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pEncodeInfo: VkVideoEncodeInfoKHR,
):
    device.vkCmdEncodeVideoKHR(
        commandBuffer,
        pEncodeInfo,
    )

def vkCmdDecompressMemoryNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDecompressMemoryRegions: list[VkDecompressMemoryRegionNV],
):
    _lens = {len(a) for a in (pDecompressMemoryRegions,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdDecompressMemoryNV: pDecompressMemoryRegions must have the same length')
    decompressRegionCount = _lens.pop() if _lens else 0
    _pDecompressMemoryRegions = (VkDecompressMemoryRegionNV * decompressRegionCount)(*pDecompressMemoryRegions) if pDecompressMemoryRegions is not None else None
    device.vkCmdDecompressMemoryNV(commandBuffer, decompressRegionCount, _pDecompressMemoryRegions)

def vkCmdDecompressMemoryIndirectCountNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    indirectCommandsAddress: c_uint64,
    indirectCommandsCountAddress: c_uint64,
    stride: c_uint32,
):
    device.vkCmdDecompressMemoryIndirectCountNV(
        commandBuffer,
        indirectCommandsAddress,
        indirectCommandsCountAddress,
        stride,
    )

def vkGetPartitionedAccelerationStructuresBuildSizesNV(
    device: Device,
    pInfo: VkPartitionedAccelerationStructureInstancesInputNV,
) -> object:
    _pSizeInfo = VkAccelerationStructureBuildSizesInfoKHR()
    device.vkGetPartitionedAccelerationStructuresBuildSizesNV(pInfo, _pSizeInfo)
    return _pSizeInfo

def vkCmdBuildPartitionedAccelerationStructuresNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBuildInfo: VkBuildPartitionedAccelerationStructureInfoNV,
):
    device.vkCmdBuildPartitionedAccelerationStructuresNV(
        commandBuffer,
        pBuildInfo,
    )

def vkCmdDecompressMemoryEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDecompressMemoryInfoEXT: VkDecompressMemoryInfoEXT,
):
    device.vkCmdDecompressMemoryEXT(
        commandBuffer,
        pDecompressMemoryInfoEXT,
    )

def vkCmdDecompressMemoryIndirectCountEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    decompressionMethod: c_uint64,
    indirectCommandsAddress: c_uint64,
    indirectCommandsCountAddress: c_uint64,
    maxDecompressionCount: c_uint32,
    stride: c_uint32,
):
    device.vkCmdDecompressMemoryIndirectCountEXT(
        commandBuffer,
        decompressionMethod,
        indirectCommandsAddress,
        indirectCommandsCountAddress,
        maxDecompressionCount,
        stride,
    )

def vkCreateCuModuleNVX(
    device: Device,
    pCreateInfo: VkCuModuleCreateInfoNVX,
    pAllocator: VkAllocationCallbacks,
) -> VkCuModuleNVX:
    pModule = VkCuModuleNVX()
    check(
        device.vkCreateCuModuleNVX(
            pCreateInfo,
            pAllocator,
            pModule,
        ), (0,), 'vkCreateCuModuleNVX'
    )
    return pModule

def vkCreateCuFunctionNVX(
    device: Device,
    pCreateInfo: VkCuFunctionCreateInfoNVX,
    pAllocator: VkAllocationCallbacks,
) -> VkCuFunctionNVX:
    pFunction = VkCuFunctionNVX()
    check(
        device.vkCreateCuFunctionNVX(
            pCreateInfo,
            pAllocator,
            pFunction,
        ), (0,), 'vkCreateCuFunctionNVX'
    )
    return pFunction

def vkDestroyCuModuleNVX(
    device: Device,
    module: VkCuModuleNVX,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyCuModuleNVX(
        module,
        pAllocator,
    )

def vkDestroyCuFunctionNVX(
    device: Device,
    function: VkCuFunctionNVX,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyCuFunctionNVX(
        function,
        pAllocator,
    )

def vkCmdCuLaunchKernelNVX(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pLaunchInfo: VkCuLaunchInfoNVX,
):
    device.vkCmdCuLaunchKernelNVX(
        commandBuffer,
        pLaunchInfo,
    )

def vkGetDescriptorSetLayoutSizeEXT(
    device: Device,
    layout: VkDescriptorSetLayout,
) -> object:
    _pLayoutSizeInBytes = c_uint64()
    device.vkGetDescriptorSetLayoutSizeEXT(layout, _pLayoutSizeInBytes)
    return _pLayoutSizeInBytes.value

def vkGetDescriptorSetLayoutBindingOffsetEXT(
    device: Device,
    layout: VkDescriptorSetLayout,
    binding: c_uint32,
) -> object:
    _pOffset = c_uint64()
    device.vkGetDescriptorSetLayoutBindingOffsetEXT(layout, binding, _pOffset)
    return _pOffset.value

def vkGetDescriptorEXT(
    device: Device,
    pDescriptorInfo: VkDescriptorGetInfoEXT,
    dataSize: c_size_t,
    pDescriptor: c_void_p,
):
    device.vkGetDescriptorEXT(
        pDescriptorInfo,
        dataSize,
        pDescriptor,
    )

def vkCmdBindDescriptorBuffersEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBindingInfos: list[VkDescriptorBufferBindingInfoEXT],
):
    _lens = {len(a) for a in (pBindingInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindDescriptorBuffersEXT: pBindingInfos must have the same length')
    bufferCount = _lens.pop() if _lens else 0
    _pBindingInfos = (VkDescriptorBufferBindingInfoEXT * bufferCount)(*pBindingInfos) if pBindingInfos is not None else None
    device.vkCmdBindDescriptorBuffersEXT(commandBuffer, bufferCount, _pBindingInfos)

def vkCmdSetDescriptorBufferOffsetsEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    layout: VkPipelineLayout,
    firstSet: c_uint32,
    pBufferIndices: list[c_uint32],
    pOffsets: list[c_uint64],
):
    _lens = {len(a) for a in (pBufferIndices, pOffsets,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdSetDescriptorBufferOffsetsEXT: pBufferIndices, pOffsets must have the same length')
    setCount = _lens.pop() if _lens else 0
    _pBufferIndices = (c_uint32 * setCount)(*pBufferIndices) if pBufferIndices is not None else None
    _pOffsets = (c_uint64 * setCount)(*pOffsets) if pOffsets is not None else None
    device.vkCmdSetDescriptorBufferOffsetsEXT(commandBuffer, pipelineBindPoint, layout, firstSet, setCount, _pBufferIndices, _pOffsets)

def vkCmdBindDescriptorBufferEmbeddedSamplersEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pipelineBindPoint: c_int32,
    layout: VkPipelineLayout,
    set: c_uint32,
):
    device.vkCmdBindDescriptorBufferEmbeddedSamplersEXT(
        commandBuffer,
        pipelineBindPoint,
        layout,
        set,
    )

def vkGetBufferOpaqueCaptureDescriptorDataEXT(
    device: Device,
    pInfo: VkBufferCaptureDescriptorDataInfoEXT,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetBufferOpaqueCaptureDescriptorDataEXT(
            pInfo,
            pData,
        ), (0,), 'vkGetBufferOpaqueCaptureDescriptorDataEXT'
    )

def vkGetImageOpaqueCaptureDescriptorDataEXT(
    device: Device,
    pInfo: VkImageCaptureDescriptorDataInfoEXT,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetImageOpaqueCaptureDescriptorDataEXT(
            pInfo,
            pData,
        ), (0,), 'vkGetImageOpaqueCaptureDescriptorDataEXT'
    )

def vkGetImageViewOpaqueCaptureDescriptorDataEXT(
    device: Device,
    pInfo: VkImageViewCaptureDescriptorDataInfoEXT,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetImageViewOpaqueCaptureDescriptorDataEXT(
            pInfo,
            pData,
        ), (0,), 'vkGetImageViewOpaqueCaptureDescriptorDataEXT'
    )

def vkGetSamplerOpaqueCaptureDescriptorDataEXT(
    device: Device,
    pInfo: VkSamplerCaptureDescriptorDataInfoEXT,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetSamplerOpaqueCaptureDescriptorDataEXT(
            pInfo,
            pData,
        ), (0,), 'vkGetSamplerOpaqueCaptureDescriptorDataEXT'
    )

def vkGetAccelerationStructureOpaqueCaptureDescriptorDataEXT(
    device: Device,
    pInfo: VkAccelerationStructureCaptureDescriptorDataInfoEXT,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetAccelerationStructureOpaqueCaptureDescriptorDataEXT(
            pInfo,
            pData,
        ), (0,), 'vkGetAccelerationStructureOpaqueCaptureDescriptorDataEXT'
    )

def vkSetDeviceMemoryPriorityEXT(
    device: Device,
    memory: VkDeviceMemory,
    priority: c_float,
):
    device.vkSetDeviceMemoryPriorityEXT(
        memory,
        priority,
    )

def vkAcquireDrmDisplayEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    drmFd: c_int32,
    display: VkDisplayKHR,
) -> int:
    return check(
        instance.vkAcquireDrmDisplayEXT(
            physicalDevice,
            drmFd,
            display,
        ), (0,), 'vkAcquireDrmDisplayEXT'
    )

def vkGetDrmDisplayEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    drmFd: c_int32,
    connectorId: c_uint32,
) -> VkDisplayKHR:
    display = VkDisplayKHR()
    check(
        instance.vkGetDrmDisplayEXT(
            physicalDevice,
            drmFd,
            connectorId,
            display,
        ), (0,), 'vkGetDrmDisplayEXT'
    )
    return display

def vkWaitForPresent2KHR(
    device: Device,
    swapchain: VkSwapchainKHR,
    pPresentWait2Info: VkPresentWait2InfoKHR,
) -> int:
    return check(
        device.vkWaitForPresent2KHR(
            swapchain,
            pPresentWait2Info,
        ), (0, 2, 1000001003), 'vkWaitForPresent2KHR'
    )

def vkWaitForPresentKHR(
    device: Device,
    swapchain: VkSwapchainKHR,
    presentId: c_uint64,
    timeout: c_uint64,
) -> int:
    return check(
        device.vkWaitForPresentKHR(
            swapchain,
            presentId,
            timeout,
        ), (0, 2, 1000001003), 'vkWaitForPresentKHR'
    )

def vkCreateBufferCollectionFUCHSIA(
    device: Device,
    pCreateInfo: VkBufferCollectionCreateInfoFUCHSIA,
    pAllocator: VkAllocationCallbacks,
) -> VkBufferCollectionFUCHSIA:
    pCollection = VkBufferCollectionFUCHSIA()
    check(
        device.vkCreateBufferCollectionFUCHSIA(
            pCreateInfo,
            pAllocator,
            pCollection,
        ), (0,), 'vkCreateBufferCollectionFUCHSIA'
    )
    return pCollection

def vkSetBufferCollectionBufferConstraintsFUCHSIA(
    device: Device,
    collection: VkBufferCollectionFUCHSIA,
    pBufferConstraintsInfo: VkBufferConstraintsInfoFUCHSIA,
) -> int:
    return check(
        device.vkSetBufferCollectionBufferConstraintsFUCHSIA(
            collection,
            pBufferConstraintsInfo,
        ), (0,), 'vkSetBufferCollectionBufferConstraintsFUCHSIA'
    )

def vkSetBufferCollectionImageConstraintsFUCHSIA(
    device: Device,
    collection: VkBufferCollectionFUCHSIA,
    pImageConstraintsInfo: VkImageConstraintsInfoFUCHSIA,
) -> int:
    return check(
        device.vkSetBufferCollectionImageConstraintsFUCHSIA(
            collection,
            pImageConstraintsInfo,
        ), (0,), 'vkSetBufferCollectionImageConstraintsFUCHSIA'
    )

def vkDestroyBufferCollectionFUCHSIA(
    device: Device,
    collection: VkBufferCollectionFUCHSIA,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyBufferCollectionFUCHSIA(
        collection,
        pAllocator,
    )

def vkGetBufferCollectionPropertiesFUCHSIA(
    device: Device,
    collection: VkBufferCollectionFUCHSIA,
) -> object:
    _pProperties = VkBufferCollectionPropertiesFUCHSIA()
    _res = check(device.vkGetBufferCollectionPropertiesFUCHSIA(collection, _pProperties), (0,), 'vkGetBufferCollectionPropertiesFUCHSIA')
    return _pProperties

def vkCreateCudaModuleNV(
    device: Device,
    pCreateInfo: VkCudaModuleCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkCudaModuleNV:
    pModule = VkCudaModuleNV()
    check(
        device.vkCreateCudaModuleNV(
            pCreateInfo,
            pAllocator,
            pModule,
        ), (0,), 'vkCreateCudaModuleNV'
    )
    return pModule

def vkGetCudaModuleCacheNV(
    device: Device,
    module: VkCudaModuleNV,
    pCacheSize: c_size_t,
    pCacheData: c_void_p,
) -> int:
    return check(
        device.vkGetCudaModuleCacheNV(
            module,
            pCacheSize,
            pCacheData,
        ), (0, 5), 'vkGetCudaModuleCacheNV'
    )

def vkCreateCudaFunctionNV(
    device: Device,
    pCreateInfo: VkCudaFunctionCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkCudaFunctionNV:
    pFunction = VkCudaFunctionNV()
    check(
        device.vkCreateCudaFunctionNV(
            pCreateInfo,
            pAllocator,
            pFunction,
        ), (0,), 'vkCreateCudaFunctionNV'
    )
    return pFunction

def vkDestroyCudaModuleNV(
    device: Device,
    module: VkCudaModuleNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyCudaModuleNV(
        module,
        pAllocator,
    )

def vkDestroyCudaFunctionNV(
    device: Device,
    function: VkCudaFunctionNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyCudaFunctionNV(
        function,
        pAllocator,
    )

def vkCmdCudaLaunchKernelNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pLaunchInfo: VkCudaLaunchInfoNV,
):
    device.vkCmdCudaLaunchKernelNV(
        commandBuffer,
        pLaunchInfo,
    )

def vkCmdBeginRendering(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRenderingInfo: VkRenderingInfo,
):
    device.vkCmdBeginRendering(
        commandBuffer,
        pRenderingInfo,
    )

def vkCmdEndRendering(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdEndRendering(
        commandBuffer,
    )

def vkCmdEndRendering2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pRenderingEndInfo: VkRenderingEndInfoKHR,
):
    device.vkCmdEndRendering2KHR(
        commandBuffer,
        pRenderingEndInfo,
    )

def vkGetDescriptorSetLayoutHostMappingInfoVALVE(
    device: Device,
    pBindingReference: VkDescriptorSetBindingReferenceVALVE,
) -> object:
    _pHostMapping = VkDescriptorSetLayoutHostMappingInfoVALVE()
    device.vkGetDescriptorSetLayoutHostMappingInfoVALVE(pBindingReference, _pHostMapping)
    return _pHostMapping

def vkGetDescriptorSetHostMappingVALVE(
    device: Device,
    descriptorSet: VkDescriptorSet,
    ppData: c_void_p,
):
    device.vkGetDescriptorSetHostMappingVALVE(
        descriptorSet,
        ppData,
    )

def vkCreateMicromapEXT(
    device: Device,
    pCreateInfo: VkMicromapCreateInfoEXT,
    pAllocator: VkAllocationCallbacks,
) -> VkMicromapEXT:
    pMicromap = VkMicromapEXT()
    check(
        device.vkCreateMicromapEXT(
            pCreateInfo,
            pAllocator,
            pMicromap,
        ), (0,), 'vkCreateMicromapEXT'
    )
    return pMicromap

def vkCmdBuildMicromapsEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfos: list[VkMicromapBuildInfoEXT],
):
    _lens = {len(a) for a in (pInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBuildMicromapsEXT: pInfos must have the same length')
    infoCount = _lens.pop() if _lens else 0
    _pInfos = (VkMicromapBuildInfoEXT * infoCount)(*pInfos) if pInfos is not None else None
    device.vkCmdBuildMicromapsEXT(commandBuffer, infoCount, _pInfos)

def vkBuildMicromapsEXT(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfos: list[VkMicromapBuildInfoEXT],
) -> int:
    _lens = {len(a) for a in (pInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBuildMicromapsEXT: pInfos must have the same length')
    infoCount = _lens.pop() if _lens else 0
    _pInfos = (VkMicromapBuildInfoEXT * infoCount)(*pInfos) if pInfos is not None else None
    return check(device.vkBuildMicromapsEXT(deferredOperation, infoCount, _pInfos), (0, 1000268002, 1000268003), 'vkBuildMicromapsEXT')

def vkDestroyMicromapEXT(
    device: Device,
    micromap: VkMicromapEXT,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyMicromapEXT(
        micromap,
        pAllocator,
    )

def vkCmdCopyMicromapEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkCopyMicromapInfoEXT,
):
    device.vkCmdCopyMicromapEXT(
        commandBuffer,
        pInfo,
    )

def vkCopyMicromapEXT(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfo: VkCopyMicromapInfoEXT,
) -> int:
    return check(
        device.vkCopyMicromapEXT(
            deferredOperation,
            pInfo,
        ), (0, 1000268002, 1000268003), 'vkCopyMicromapEXT'
    )

def vkCmdCopyMicromapToMemoryEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkCopyMicromapToMemoryInfoEXT,
):
    device.vkCmdCopyMicromapToMemoryEXT(
        commandBuffer,
        pInfo,
    )

def vkCopyMicromapToMemoryEXT(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfo: VkCopyMicromapToMemoryInfoEXT,
) -> int:
    return check(
        device.vkCopyMicromapToMemoryEXT(
            deferredOperation,
            pInfo,
        ), (0, 1000268002, 1000268003), 'vkCopyMicromapToMemoryEXT'
    )

def vkCmdCopyMemoryToMicromapEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkCopyMemoryToMicromapInfoEXT,
):
    device.vkCmdCopyMemoryToMicromapEXT(
        commandBuffer,
        pInfo,
    )

def vkCopyMemoryToMicromapEXT(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pInfo: VkCopyMemoryToMicromapInfoEXT,
) -> int:
    return check(
        device.vkCopyMemoryToMicromapEXT(
            deferredOperation,
            pInfo,
        ), (0, 1000268002, 1000268003), 'vkCopyMemoryToMicromapEXT'
    )

def vkCmdWriteMicromapsPropertiesEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pMicromaps: list[VkMicromapEXT],
    queryType: c_int32,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
):
    _lens = {len(a) for a in (pMicromaps,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdWriteMicromapsPropertiesEXT: pMicromaps must have the same length')
    micromapCount = _lens.pop() if _lens else 0
    _pMicromaps = (VkMicromapEXT * micromapCount)(*pMicromaps) if pMicromaps is not None else None
    device.vkCmdWriteMicromapsPropertiesEXT(commandBuffer, micromapCount, _pMicromaps, queryType, queryPool, firstQuery)

def vkWriteMicromapsPropertiesEXT(
    device: Device,
    pMicromaps: list[VkMicromapEXT],
    queryType: c_int32,
    dataSize: c_size_t,
    pData: c_void_p,
    stride: c_size_t,
) -> int:
    _lens = {len(a) for a in (pMicromaps,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkWriteMicromapsPropertiesEXT: pMicromaps must have the same length')
    micromapCount = _lens.pop() if _lens else 0
    _pMicromaps = (VkMicromapEXT * micromapCount)(*pMicromaps) if pMicromaps is not None else None
    return check(device.vkWriteMicromapsPropertiesEXT(micromapCount, _pMicromaps, queryType, dataSize, pData, stride), (0,), 'vkWriteMicromapsPropertiesEXT')

def vkGetDeviceMicromapCompatibilityEXT(
    device: Device,
    pVersionInfo: VkMicromapVersionInfoEXT,
) -> object:
    _pCompatibility = c_int32()
    device.vkGetDeviceMicromapCompatibilityEXT(pVersionInfo, _pCompatibility)
    return _pCompatibility.value

def vkGetMicromapBuildSizesEXT(
    device: Device,
    buildType: c_int32,
    pBuildInfo: VkMicromapBuildInfoEXT,
) -> object:
    _pSizeInfo = VkMicromapBuildSizesInfoEXT()
    device.vkGetMicromapBuildSizesEXT(buildType, pBuildInfo, _pSizeInfo)
    return _pSizeInfo

def vkGetShaderModuleIdentifierEXT(
    device: Device,
    shaderModule: VkShaderModule,
) -> object:
    _pIdentifier = VkShaderModuleIdentifierEXT()
    device.vkGetShaderModuleIdentifierEXT(shaderModule, _pIdentifier)
    return _pIdentifier

def vkGetShaderModuleCreateInfoIdentifierEXT(
    device: Device,
    pCreateInfo: VkShaderModuleCreateInfo,
) -> object:
    _pIdentifier = VkShaderModuleIdentifierEXT()
    device.vkGetShaderModuleCreateInfoIdentifierEXT(pCreateInfo, _pIdentifier)
    return _pIdentifier

def vkGetImageSubresourceLayout2(
    device: Device,
    image: VkImage,
    pSubresource: VkImageSubresource2,
) -> object:
    _pLayout = VkSubresourceLayout2()
    device.vkGetImageSubresourceLayout2(image, pSubresource, _pLayout)
    return _pLayout

def vkGetPipelinePropertiesEXT(
    device: Device,
    pPipelineInfo: VkPipelineInfoKHR,
) -> object:
    _pPipelineProperties = VkBaseOutStructure()
    _res = check(device.vkGetPipelinePropertiesEXT(pPipelineInfo, _pPipelineProperties), (0,), 'vkGetPipelinePropertiesEXT')
    return _pPipelineProperties

def vkExportMetalObjectsEXT(
    device: Device,
) -> object:
    _pMetalObjectsInfo = VkExportMetalObjectsInfoEXT()
    device.vkExportMetalObjectsEXT(_pMetalObjectsInfo)
    return _pMetalObjectsInfo

def vkCmdBindTileMemoryQCOM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pTileMemoryBindInfo: VkTileMemoryBindInfoQCOM,
):
    device.vkCmdBindTileMemoryQCOM(
        commandBuffer,
        pTileMemoryBindInfo,
    )

def vkGetFramebufferTilePropertiesQCOM(
    device: Device,
    framebuffer: VkFramebuffer,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetFramebufferTilePropertiesQCOM(framebuffer, _count, None), (0, 5), 'vkGetFramebufferTilePropertiesQCOM')
        if _count.value == 0:
            return []
        _items = (VkTilePropertiesQCOM * _count.value)()
        if check(device.vkGetFramebufferTilePropertiesQCOM(framebuffer, _count, _items), (0, 5), 'vkGetFramebufferTilePropertiesQCOM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDynamicRenderingTilePropertiesQCOM(
    device: Device,
    pRenderingInfo: VkRenderingInfo,
) -> object:
    _pProperties = VkTilePropertiesQCOM()
    _res = check(device.vkGetDynamicRenderingTilePropertiesQCOM(pRenderingInfo, _pProperties), (0,), 'vkGetDynamicRenderingTilePropertiesQCOM')
    return _pProperties

def vkGetPhysicalDeviceOpticalFlowImageFormatsNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pOpticalFlowImageFormatInfo: VkOpticalFlowImageFormatInfoNV,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceOpticalFlowImageFormatsNV(physicalDevice, pOpticalFlowImageFormatInfo, _count, None), (0, 5), 'vkGetPhysicalDeviceOpticalFlowImageFormatsNV')
        if _count.value == 0:
            return []
        _items = (VkOpticalFlowImageFormatPropertiesNV * _count.value)()
        if check(instance.vkGetPhysicalDeviceOpticalFlowImageFormatsNV(physicalDevice, pOpticalFlowImageFormatInfo, _count, _items), (0, 5), 'vkGetPhysicalDeviceOpticalFlowImageFormatsNV') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateOpticalFlowSessionNV(
    device: Device,
    pCreateInfo: VkOpticalFlowSessionCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkOpticalFlowSessionNV:
    pSession = VkOpticalFlowSessionNV()
    check(
        device.vkCreateOpticalFlowSessionNV(
            pCreateInfo,
            pAllocator,
            pSession,
        ), (0,), 'vkCreateOpticalFlowSessionNV'
    )
    return pSession

def vkDestroyOpticalFlowSessionNV(
    device: Device,
    session: VkOpticalFlowSessionNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyOpticalFlowSessionNV(
        session,
        pAllocator,
    )

def vkBindOpticalFlowSessionImageNV(
    device: Device,
    session: VkOpticalFlowSessionNV,
    bindingPoint: c_int32,
    view: VkImageView,
    layout: c_int32,
) -> int:
    return check(
        device.vkBindOpticalFlowSessionImageNV(
            session,
            bindingPoint,
            view,
            layout,
        ), (0,), 'vkBindOpticalFlowSessionImageNV'
    )

def vkCmdOpticalFlowExecuteNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    session: VkOpticalFlowSessionNV,
    pExecuteInfo: VkOpticalFlowExecuteInfoNV,
):
    device.vkCmdOpticalFlowExecuteNV(
        commandBuffer,
        session,
        pExecuteInfo,
    )

def vkGetDeviceFaultInfoEXT(
    device: Device,
) -> object:
    _pFaultCounts = VkDeviceFaultCountsEXT()
    _pFaultInfo = VkDeviceFaultInfoEXT()
    _res = check(device.vkGetDeviceFaultInfoEXT(_pFaultCounts, _pFaultInfo), (0, 5), 'vkGetDeviceFaultInfoEXT')
    return ((_pFaultCounts, _pFaultInfo), _res)

def vkGetDeviceFaultReportsKHR(
    device: Device,
    timeout: c_uint64,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetDeviceFaultReportsKHR(timeout, _count, None), (0, 5, 2), 'vkGetDeviceFaultReportsKHR')
        if _count.value == 0:
            return []
        _items = (VkDeviceFaultInfoKHR * _count.value)()
        if check(device.vkGetDeviceFaultReportsKHR(timeout, _count, _items), (0, 5, 2), 'vkGetDeviceFaultReportsKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDeviceFaultDebugInfoKHR(
    device: Device,
) -> object:
    _pDebugInfo = VkDeviceFaultDebugInfoKHR()
    _res = check(device.vkGetDeviceFaultDebugInfoKHR(_pDebugInfo), (0, 5), 'vkGetDeviceFaultDebugInfoKHR')
    return (_pDebugInfo, _res)

def vkCmdSetDepthBias2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDepthBiasInfo: VkDepthBiasInfoEXT,
):
    device.vkCmdSetDepthBias2EXT(
        commandBuffer,
        pDepthBiasInfo,
    )

def vkReleaseSwapchainImagesKHR(
    device: Device,
    pReleaseInfo: VkReleaseSwapchainImagesInfoKHR,
) -> int:
    return check(
        device.vkReleaseSwapchainImagesKHR(
            pReleaseInfo,
        ), (0,), 'vkReleaseSwapchainImagesKHR'
    )

def vkGetDeviceImageSubresourceLayout(
    device: Device,
    pInfo: VkDeviceImageSubresourceInfo,
) -> object:
    _pLayout = VkSubresourceLayout2()
    device.vkGetDeviceImageSubresourceLayout(pInfo, _pLayout)
    return _pLayout

def vkMapMemory2(
    device: Device,
    pMemoryMapInfo: VkMemoryMapInfo,
    ppData: c_void_p,
) -> int:
    return check(
        device.vkMapMemory2(
            pMemoryMapInfo,
            ppData,
        ), (0,), 'vkMapMemory2'
    )

def vkUnmapMemory2(
    device: Device,
    pMemoryUnmapInfo: VkMemoryUnmapInfo,
) -> int:
    return check(
        device.vkUnmapMemory2(
            pMemoryUnmapInfo,
        ), (0,), 'vkUnmapMemory2'
    )

def vkCreateShadersEXT(
    device: Device,
    pCreateInfos: list[VkShaderCreateInfoEXT],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateShadersEXT: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkShaderCreateInfoEXT * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pShaders = (VkShaderEXT * createInfoCount)()
    check(device.vkCreateShadersEXT(createInfoCount, _pCreateInfos, pAllocator, _pShaders), (0, 1000482000), 'vkCreateShadersEXT')
    return list(_pShaders)

def vkDestroyShaderEXT(
    device: Device,
    shader: VkShaderEXT,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyShaderEXT(
        shader,
        pAllocator,
    )

def vkGetShaderBinaryDataEXT(
    device: Device,
    shader: VkShaderEXT,
    pDataSize: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetShaderBinaryDataEXT(
            shader,
            pDataSize,
            pData,
        ), (0, 5), 'vkGetShaderBinaryDataEXT'
    )

def vkCmdBindShadersEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pStages: list[c_int32],
    pShaders: list[VkShaderEXT],
):
    _lens = {len(a) for a in (pStages, pShaders,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindShadersEXT: pStages, pShaders must have the same length')
    stageCount = _lens.pop() if _lens else 0
    _pStages = (c_int32 * stageCount)(*pStages) if pStages is not None else None
    _pShaders = (VkShaderEXT * stageCount)(*pShaders) if pShaders is not None else None
    device.vkCmdBindShadersEXT(commandBuffer, stageCount, _pStages, _pShaders)

def vkSetSwapchainPresentTimingQueueSizeEXT(
    device: Device,
    swapchain: VkSwapchainKHR,
    size: c_uint32,
) -> int:
    return check(
        device.vkSetSwapchainPresentTimingQueueSizeEXT(
            swapchain,
            size,
        ), (0, 1), 'vkSetSwapchainPresentTimingQueueSizeEXT'
    )

def vkGetSwapchainTimingPropertiesEXT(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> object:
    _pSwapchainTimingProperties = VkSwapchainTimingPropertiesEXT()
    _pSwapchainTimingPropertiesCounter = c_uint64()
    _res = check(device.vkGetSwapchainTimingPropertiesEXT(swapchain, _pSwapchainTimingProperties, _pSwapchainTimingPropertiesCounter), (0, 1), 'vkGetSwapchainTimingPropertiesEXT')
    return ((_pSwapchainTimingProperties, _pSwapchainTimingPropertiesCounter.value), _res)

def vkGetSwapchainTimeDomainPropertiesEXT(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> object:
    _pSwapchainTimeDomainProperties = VkSwapchainTimeDomainPropertiesEXT()
    _pTimeDomainsCounter = c_uint64()
    _res = check(device.vkGetSwapchainTimeDomainPropertiesEXT(swapchain, _pSwapchainTimeDomainProperties, _pTimeDomainsCounter), (0, 5), 'vkGetSwapchainTimeDomainPropertiesEXT')
    return ((_pSwapchainTimeDomainProperties, _pTimeDomainsCounter.value), _res)

def vkGetPastPresentationTimingEXT(
    device: Device,
    pPastPresentationTimingInfo: VkPastPresentationTimingInfoEXT,
) -> object:
    _pPastPresentationTimingProperties = VkPastPresentationTimingPropertiesEXT()
    _res = check(device.vkGetPastPresentationTimingEXT(pPastPresentationTimingInfo, _pPastPresentationTimingProperties), (0, 5), 'vkGetPastPresentationTimingEXT')
    return (_pPastPresentationTimingProperties, _res)

def vkGetScreenBufferPropertiesQNX(
    device: Device,
    buffer: object,
) -> object:
    _pProperties = VkScreenBufferPropertiesQNX()
    _res = check(device.vkGetScreenBufferPropertiesQNX(buffer, _pProperties), (0,), 'vkGetScreenBufferPropertiesQNX')
    return _pProperties

def vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR')
        if _count.value == 0:
            return []
        _items = (VkCooperativeMatrixPropertiesKHR * _count.value)()
        if check(instance.vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceCooperativeMatrixProperties2EXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pCooperativeMatrixInfo: VkPhysicalDeviceCooperativeMatrixInfo2EXT,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceCooperativeMatrixProperties2EXT(physicalDevice, pCooperativeMatrixInfo, _count, None), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixProperties2EXT')
        if _count.value == 0:
            return []
        _items = (VkCooperativeMatrixProperties2EXT * _count.value)()
        if check(instance.vkGetPhysicalDeviceCooperativeMatrixProperties2EXT(physicalDevice, pCooperativeMatrixInfo, _count, _items), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixProperties2EXT') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetExecutionGraphPipelineScratchSizeAMDX(
    device: Device,
    executionGraph: VkPipeline,
) -> object:
    _pSizeInfo = VkExecutionGraphPipelineScratchSizeAMDX()
    _res = check(device.vkGetExecutionGraphPipelineScratchSizeAMDX(executionGraph, _pSizeInfo), (0,), 'vkGetExecutionGraphPipelineScratchSizeAMDX')
    return _pSizeInfo

def vkGetExecutionGraphPipelineNodeIndexAMDX(
    device: Device,
    executionGraph: VkPipeline,
    pNodeInfo: VkPipelineShaderStageNodeCreateInfoAMDX,
) -> object:
    _pNodeIndex = c_uint32()
    _res = check(device.vkGetExecutionGraphPipelineNodeIndexAMDX(executionGraph, pNodeInfo, _pNodeIndex), (0,), 'vkGetExecutionGraphPipelineNodeIndexAMDX')
    return _pNodeIndex.value

def vkCreateExecutionGraphPipelinesAMDX(
    device: Device,
    pipelineCache: VkPipelineCache,
    pCreateInfos: list[VkExecutionGraphPipelineCreateInfoAMDX],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateExecutionGraphPipelinesAMDX: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkExecutionGraphPipelineCreateInfoAMDX * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pPipelines = (VkPipeline * createInfoCount)()
    check(device.vkCreateExecutionGraphPipelinesAMDX(pipelineCache, createInfoCount, _pCreateInfos, pAllocator, _pPipelines), (0, 1000297000), 'vkCreateExecutionGraphPipelinesAMDX')
    return list(_pPipelines)

def vkCmdInitializeGraphScratchMemoryAMDX(
    device: Device,
    commandBuffer: VkCommandBuffer,
    executionGraph: VkPipeline,
    scratch: c_uint64,
    scratchSize: c_uint64,
):
    device.vkCmdInitializeGraphScratchMemoryAMDX(
        commandBuffer,
        executionGraph,
        scratch,
        scratchSize,
    )

def vkCmdDispatchGraphAMDX(
    device: Device,
    commandBuffer: VkCommandBuffer,
    scratch: c_uint64,
    scratchSize: c_uint64,
    pCountInfo: VkDispatchGraphCountInfoAMDX,
):
    device.vkCmdDispatchGraphAMDX(
        commandBuffer,
        scratch,
        scratchSize,
        pCountInfo,
    )

def vkCmdDispatchGraphIndirectAMDX(
    device: Device,
    commandBuffer: VkCommandBuffer,
    scratch: c_uint64,
    scratchSize: c_uint64,
    pCountInfo: VkDispatchGraphCountInfoAMDX,
):
    device.vkCmdDispatchGraphIndirectAMDX(
        commandBuffer,
        scratch,
        scratchSize,
        pCountInfo,
    )

def vkCmdDispatchGraphIndirectCountAMDX(
    device: Device,
    commandBuffer: VkCommandBuffer,
    scratch: c_uint64,
    scratchSize: c_uint64,
    countInfo: c_uint64,
):
    device.vkCmdDispatchGraphIndirectCountAMDX(
        commandBuffer,
        scratch,
        scratchSize,
        countInfo,
    )

def vkCreateGpaSessionAMD(
    device: Device,
    pCreateInfo: VkGpaSessionCreateInfoAMD,
    pAllocator: VkAllocationCallbacks,
) -> VkGpaSessionAMD:
    pGpaSession = VkGpaSessionAMD()
    check(
        device.vkCreateGpaSessionAMD(
            pCreateInfo,
            pAllocator,
            pGpaSession,
        ), (0,), 'vkCreateGpaSessionAMD'
    )
    return pGpaSession

def vkDestroyGpaSessionAMD(
    device: Device,
    gpaSession: VkGpaSessionAMD,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyGpaSessionAMD(
        gpaSession,
        pAllocator,
    )

def vkSetGpaDeviceClockModeAMD(
    device: Device,
) -> object:
    _pInfo = VkGpaDeviceClockModeInfoAMD()
    _res = check(device.vkSetGpaDeviceClockModeAMD(_pInfo), (0,), 'vkSetGpaDeviceClockModeAMD')
    return _pInfo

def vkGetGpaDeviceClockInfoAMD(
    device: Device,
) -> object:
    _pInfo = VkGpaDeviceGetClockInfoAMD()
    _res = check(device.vkGetGpaDeviceClockInfoAMD(_pInfo), (0,), 'vkGetGpaDeviceClockInfoAMD')
    return _pInfo

def vkCmdBeginGpaSessionAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    gpaSession: VkGpaSessionAMD,
) -> int:
    return check(
        device.vkCmdBeginGpaSessionAMD(
            commandBuffer,
            gpaSession,
        ), (0,), 'vkCmdBeginGpaSessionAMD'
    )

def vkCmdEndGpaSessionAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    gpaSession: VkGpaSessionAMD,
) -> int:
    return check(
        device.vkCmdEndGpaSessionAMD(
            commandBuffer,
            gpaSession,
        ), (0,), 'vkCmdEndGpaSessionAMD'
    )

def vkCmdBeginGpaSampleAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    gpaSession: VkGpaSessionAMD,
    pGpaSampleBeginInfo: VkGpaSampleBeginInfoAMD,
) -> object:
    _pSampleID = c_uint32()
    _res = check(device.vkCmdBeginGpaSampleAMD(commandBuffer, gpaSession, pGpaSampleBeginInfo, _pSampleID), (0,), 'vkCmdBeginGpaSampleAMD')
    return _pSampleID.value

def vkCmdEndGpaSampleAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    gpaSession: VkGpaSessionAMD,
    sampleID: c_uint32,
):
    device.vkCmdEndGpaSampleAMD(
        commandBuffer,
        gpaSession,
        sampleID,
    )

def vkGetGpaSessionStatusAMD(
    device: Device,
    gpaSession: VkGpaSessionAMD,
) -> int:
    return check(
        device.vkGetGpaSessionStatusAMD(
            gpaSession,
        ), (0,), 'vkGetGpaSessionStatusAMD'
    )

def vkGetGpaSessionResultsAMD(
    device: Device,
    gpaSession: VkGpaSessionAMD,
    sampleID: c_uint32,
    pSizeInBytes: c_size_t,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetGpaSessionResultsAMD(
            gpaSession,
            sampleID,
            pSizeInBytes,
            pData,
        ), (0,), 'vkGetGpaSessionResultsAMD'
    )

def vkResetGpaSessionAMD(
    device: Device,
    gpaSession: VkGpaSessionAMD,
) -> int:
    return check(
        device.vkResetGpaSessionAMD(
            gpaSession,
        ), (0,), 'vkResetGpaSessionAMD'
    )

def vkCmdCopyGpaSessionResultsAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    gpaSession: VkGpaSessionAMD,
):
    device.vkCmdCopyGpaSessionResultsAMD(
        commandBuffer,
        gpaSession,
    )

def vkCmdBindDescriptorSets2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBindDescriptorSetsInfo: VkBindDescriptorSetsInfo,
):
    device.vkCmdBindDescriptorSets2(
        commandBuffer,
        pBindDescriptorSetsInfo,
    )

def vkCmdPushConstants2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pPushConstantsInfo: VkPushConstantsInfo,
):
    device.vkCmdPushConstants2(
        commandBuffer,
        pPushConstantsInfo,
    )

def vkCmdPushDescriptorSet2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pPushDescriptorSetInfo: VkPushDescriptorSetInfo,
):
    device.vkCmdPushDescriptorSet2(
        commandBuffer,
        pPushDescriptorSetInfo,
    )

def vkCmdPushDescriptorSetWithTemplate2(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pPushDescriptorSetWithTemplateInfo: VkPushDescriptorSetWithTemplateInfo,
):
    device.vkCmdPushDescriptorSetWithTemplate2(
        commandBuffer,
        pPushDescriptorSetWithTemplateInfo,
    )

def vkCmdSetDescriptorBufferOffsets2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pSetDescriptorBufferOffsetsInfo: VkSetDescriptorBufferOffsetsInfoEXT,
):
    device.vkCmdSetDescriptorBufferOffsets2EXT(
        commandBuffer,
        pSetDescriptorBufferOffsetsInfo,
    )

def vkCmdBindDescriptorBufferEmbeddedSamplers2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBindDescriptorBufferEmbeddedSamplersInfo: VkBindDescriptorBufferEmbeddedSamplersInfoEXT,
):
    device.vkCmdBindDescriptorBufferEmbeddedSamplers2EXT(
        commandBuffer,
        pBindDescriptorBufferEmbeddedSamplersInfo,
    )

def vkSetLatencySleepModeNV(
    device: Device,
    swapchain: VkSwapchainKHR,
    pSleepModeInfo: VkLatencySleepModeInfoNV,
) -> int:
    return check(
        device.vkSetLatencySleepModeNV(
            swapchain,
            pSleepModeInfo,
        ), (0,), 'vkSetLatencySleepModeNV'
    )

def vkLatencySleepNV(
    device: Device,
    swapchain: VkSwapchainKHR,
    pSleepInfo: VkLatencySleepInfoNV,
) -> int:
    return check(
        device.vkLatencySleepNV(
            swapchain,
            pSleepInfo,
        ), (0,), 'vkLatencySleepNV'
    )

def vkSetLatencyMarkerNV(
    device: Device,
    swapchain: VkSwapchainKHR,
    pLatencyMarkerInfo: VkSetLatencyMarkerInfoNV,
):
    device.vkSetLatencyMarkerNV(
        swapchain,
        pLatencyMarkerInfo,
    )

def vkGetLatencyTimingsNV(
    device: Device,
    swapchain: VkSwapchainKHR,
) -> object:
    _pLatencyMarkerInfo = VkGetLatencyMarkerInfoNV()
    device.vkGetLatencyTimingsNV(swapchain, _pLatencyMarkerInfo)
    return _pLatencyMarkerInfo

def vkQueueNotifyOutOfBandNV(
    device: Device,
    queue: VkQueue,
    pQueueTypeInfo: VkOutOfBandQueueTypeInfoNV,
):
    device.vkQueueNotifyOutOfBandNV(
        queue,
        pQueueTypeInfo,
    )

def vkSetLatencySleepModeLegacyNV(
    device: Device,
    lowLatencyMode: c_uint32,
    lowLatencyBoost: c_uint32,
    minimumIntervalUs: c_uint32,
):
    device.vkSetLatencySleepModeLegacyNV(
        lowLatencyMode,
        lowLatencyBoost,
        minimumIntervalUs,
    )

def vkLatencySleepLegacyNV(
    device: Device,
    signalSemaphore: VkSemaphore,
    value: c_uint64,
):
    device.vkLatencySleepLegacyNV(
        signalSemaphore,
        value,
    )

def vkSetLatencyMarkerLegacyNV(
    device: Device,
    frameID: c_uint64,
    marker: c_uint32,
):
    device.vkSetLatencyMarkerLegacyNV(
        frameID,
        marker,
    )

def vkGetLatencyTimingsLegacyNV(
    device: Device,
    pTimings: c_void_p,
):
    device.vkGetLatencyTimingsLegacyNV(
        pTimings,
    )

def vkQueueNotifyOutOfBandLegacyNV(
    device: Device,
    queue: VkQueue,
    queueType: c_uint32,
):
    device.vkQueueNotifyOutOfBandLegacyNV(
        queue,
        queueType,
    )

def vkGetSleepStatusLegacyNV(
    device: Device,
) -> object:
    _pLowLatencyMode = c_uint32()
    device.vkGetSleepStatusLegacyNV(_pLowLatencyMode)
    return _pLowLatencyMode.value

def vkShutdownLatencyDeviceLegacyNV(
    device: Device,
):
    device.vkShutdownLatencyDeviceLegacyNV(
    )

def vkCmdSetRenderingAttachmentLocations(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pLocationInfo: VkRenderingAttachmentLocationInfo,
):
    device.vkCmdSetRenderingAttachmentLocations(
        commandBuffer,
        pLocationInfo,
    )

def vkCmdSetRenderingInputAttachmentIndices(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInputAttachmentIndexInfo: VkRenderingInputAttachmentIndexInfo,
):
    device.vkCmdSetRenderingInputAttachmentIndices(
        commandBuffer,
        pInputAttachmentIndexInfo,
    )

def vkCmdSetDepthClampRangeEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    depthClampMode: c_int32,
    pDepthClampRange: VkDepthClampRangeEXT,
):
    device.vkCmdSetDepthClampRangeEXT(
        commandBuffer,
        depthClampMode,
        pDepthClampRange,
    )

def vkGetPhysicalDeviceCooperativeMatrixFlexibleDimensionsPropertiesNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceCooperativeMatrixFlexibleDimensionsPropertiesNV(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixFlexibleDimensionsPropertiesNV')
        if _count.value == 0:
            return []
        _items = (VkCooperativeMatrixFlexibleDimensionsPropertiesNV * _count.value)()
        if check(instance.vkGetPhysicalDeviceCooperativeMatrixFlexibleDimensionsPropertiesNV(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceCooperativeMatrixFlexibleDimensionsPropertiesNV') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetMemoryMetalHandleEXT(
    device: Device,
    pGetMetalHandleInfo: VkMemoryGetMetalHandleInfoEXT,
    pHandle: c_void_p,
) -> int:
    return check(
        device.vkGetMemoryMetalHandleEXT(
            pGetMetalHandleInfo,
            pHandle,
        ), (0,), 'vkGetMemoryMetalHandleEXT'
    )

def vkGetMemoryMetalHandlePropertiesEXT(
    device: Device,
    handleType: c_int32,
    pHandle: c_void_p,
) -> object:
    _pMemoryMetalHandleProperties = VkMemoryMetalHandlePropertiesEXT()
    _res = check(device.vkGetMemoryMetalHandlePropertiesEXT(handleType, pHandle, _pMemoryMetalHandleProperties), (0,), 'vkGetMemoryMetalHandlePropertiesEXT')
    return _pMemoryMetalHandleProperties

def vkGetPhysicalDeviceCooperativeVectorPropertiesEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceCooperativeVectorPropertiesEXT(physicalDevice, _count, None), (0, 5), 'vkGetPhysicalDeviceCooperativeVectorPropertiesEXT')
        if _count.value == 0:
            return []
        _items = (VkCooperativeVectorPropertiesEXT * _count.value)()
        if check(instance.vkGetPhysicalDeviceCooperativeVectorPropertiesEXT(physicalDevice, _count, _items), (0, 5), 'vkGetPhysicalDeviceCooperativeVectorPropertiesEXT') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkConvertCooperativeVectorMatrixEXT(
    device: Device,
    pInfo: VkConvertCooperativeVectorMatrixInfoEXT,
) -> int:
    return check(
        device.vkConvertCooperativeVectorMatrixEXT(
            pInfo,
        ), (0,), 'vkConvertCooperativeVectorMatrixEXT'
    )

def vkCmdConvertCooperativeVectorMatrixEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfos: list[VkConvertCooperativeVectorMatrixInfoEXT],
):
    _lens = {len(a) for a in (pInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdConvertCooperativeVectorMatrixEXT: pInfos must have the same length')
    infoCount = _lens.pop() if _lens else 0
    _pInfos = (VkConvertCooperativeVectorMatrixInfoEXT * infoCount)(*pInfos) if pInfos is not None else None
    device.vkCmdConvertCooperativeVectorMatrixEXT(commandBuffer, infoCount, _pInfos)

def vkCmdDispatchTileQCOM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDispatchTileInfo: VkDispatchTileInfoQCOM,
):
    device.vkCmdDispatchTileQCOM(
        commandBuffer,
        pDispatchTileInfo,
    )

def vkCmdBeginPerTileExecutionQCOM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pPerTileBeginInfo: VkPerTileBeginInfoQCOM,
):
    device.vkCmdBeginPerTileExecutionQCOM(
        commandBuffer,
        pPerTileBeginInfo,
    )

def vkCmdEndPerTileExecutionQCOM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pPerTileEndInfo: VkPerTileEndInfoQCOM,
):
    device.vkCmdEndPerTileExecutionQCOM(
        commandBuffer,
        pPerTileEndInfo,
    )

def vkCreateExternalComputeQueueNV(
    device: Device,
    pCreateInfo: VkExternalComputeQueueCreateInfoNV,
    pAllocator: VkAllocationCallbacks,
) -> VkExternalComputeQueueNV:
    pExternalQueue = VkExternalComputeQueueNV()
    check(
        device.vkCreateExternalComputeQueueNV(
            pCreateInfo,
            pAllocator,
            pExternalQueue,
        ), (0,), 'vkCreateExternalComputeQueueNV'
    )
    return pExternalQueue

def vkDestroyExternalComputeQueueNV(
    device: Device,
    externalQueue: VkExternalComputeQueueNV,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyExternalComputeQueueNV(
        externalQueue,
        pAllocator,
    )

def vkGetExternalComputeQueueDataNV(
    device: Device,
    externalQueue: VkExternalComputeQueueNV,
    pData: c_void_p,
) -> object:
    _params = VkExternalComputeQueueDataParamsNV()
    device.vkGetExternalComputeQueueDataNV(externalQueue, _params, pData)
    return _params

def vkEnumeratePhysicalDeviceShaderInstrumentationMetricsARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumeratePhysicalDeviceShaderInstrumentationMetricsARM(physicalDevice, _count, None), (0, 5), 'vkEnumeratePhysicalDeviceShaderInstrumentationMetricsARM')
        if _count.value == 0:
            return []
        _items = (VkShaderInstrumentationMetricDescriptionARM * _count.value)()
        if check(instance.vkEnumeratePhysicalDeviceShaderInstrumentationMetricsARM(physicalDevice, _count, _items), (0, 5), 'vkEnumeratePhysicalDeviceShaderInstrumentationMetricsARM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCreateShaderInstrumentationARM(
    device: Device,
    pCreateInfo: VkShaderInstrumentationCreateInfoARM,
    pAllocator: VkAllocationCallbacks,
) -> VkShaderInstrumentationARM:
    pInstrumentation = VkShaderInstrumentationARM()
    check(
        device.vkCreateShaderInstrumentationARM(
            pCreateInfo,
            pAllocator,
            pInstrumentation,
        ), (0,), 'vkCreateShaderInstrumentationARM'
    )
    return pInstrumentation

def vkDestroyShaderInstrumentationARM(
    device: Device,
    instrumentation: VkShaderInstrumentationARM,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyShaderInstrumentationARM(
        instrumentation,
        pAllocator,
    )

def vkCmdBeginShaderInstrumentationARM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    instrumentation: VkShaderInstrumentationARM,
):
    device.vkCmdBeginShaderInstrumentationARM(
        commandBuffer,
        instrumentation,
    )

def vkCmdEndShaderInstrumentationARM(
    device: Device,
    commandBuffer: VkCommandBuffer,
):
    device.vkCmdEndShaderInstrumentationARM(
        commandBuffer,
    )

def vkGetShaderInstrumentationValuesARM(
    device: Device,
    instrumentation: VkShaderInstrumentationARM,
    pMetricValues: c_void_p,
    flags: c_uint32,
) -> object:
    _pMetricBlockCount = c_uint32()
    _res = check(device.vkGetShaderInstrumentationValuesARM(instrumentation, _pMetricBlockCount, pMetricValues, flags), (0, 5), 'vkGetShaderInstrumentationValuesARM')
    return (_pMetricBlockCount.value, _res)

def vkClearShaderInstrumentationMetricsARM(
    device: Device,
    instrumentation: VkShaderInstrumentationARM,
):
    device.vkClearShaderInstrumentationMetricsARM(
        instrumentation,
    )

def vkCreateTensorARM(
    device: Device,
    pCreateInfo: VkTensorCreateInfoARM,
    pAllocator: VkAllocationCallbacks,
) -> VkTensorARM:
    pTensor = VkTensorARM()
    check(
        device.vkCreateTensorARM(
            pCreateInfo,
            pAllocator,
            pTensor,
        ), (0,), 'vkCreateTensorARM'
    )
    return pTensor

def vkDestroyTensorARM(
    device: Device,
    tensor: VkTensorARM,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyTensorARM(
        tensor,
        pAllocator,
    )

def vkCreateTensorViewARM(
    device: Device,
    pCreateInfo: VkTensorViewCreateInfoARM,
    pAllocator: VkAllocationCallbacks,
) -> VkTensorViewARM:
    pView = VkTensorViewARM()
    check(
        device.vkCreateTensorViewARM(
            pCreateInfo,
            pAllocator,
            pView,
        ), (0,), 'vkCreateTensorViewARM'
    )
    return pView

def vkDestroyTensorViewARM(
    device: Device,
    tensorView: VkTensorViewARM,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyTensorViewARM(
        tensorView,
        pAllocator,
    )

def vkGetTensorMemoryRequirementsARM(
    device: Device,
    pInfo: VkTensorMemoryRequirementsInfoARM,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetTensorMemoryRequirementsARM(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkBindTensorMemoryARM(
    device: Device,
    pBindInfos: list[VkBindTensorMemoryInfoARM],
) -> int:
    _lens = {len(a) for a in (pBindInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBindTensorMemoryARM: pBindInfos must have the same length')
    bindInfoCount = _lens.pop() if _lens else 0
    _pBindInfos = (VkBindTensorMemoryInfoARM * bindInfoCount)(*pBindInfos) if pBindInfos is not None else None
    return check(device.vkBindTensorMemoryARM(bindInfoCount, _pBindInfos), (0,), 'vkBindTensorMemoryARM')

def vkGetDeviceTensorMemoryRequirementsARM(
    device: Device,
    pInfo: VkDeviceTensorMemoryRequirementsARM,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetDeviceTensorMemoryRequirementsARM(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkCmdCopyTensorARM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyTensorInfo: VkCopyTensorInfoARM,
):
    device.vkCmdCopyTensorARM(
        commandBuffer,
        pCopyTensorInfo,
    )

def vkGetTensorOpaqueCaptureDescriptorDataARM(
    device: Device,
    pInfo: VkTensorCaptureDescriptorDataInfoARM,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetTensorOpaqueCaptureDescriptorDataARM(
            pInfo,
            pData,
        ), (0,), 'vkGetTensorOpaqueCaptureDescriptorDataARM'
    )

def vkGetTensorViewOpaqueCaptureDescriptorDataARM(
    device: Device,
    pInfo: VkTensorViewCaptureDescriptorDataInfoARM,
    pData: c_void_p,
) -> int:
    return check(
        device.vkGetTensorViewOpaqueCaptureDescriptorDataARM(
            pInfo,
            pData,
        ), (0,), 'vkGetTensorViewOpaqueCaptureDescriptorDataARM'
    )

def vkGetPhysicalDeviceExternalTensorPropertiesARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pExternalTensorInfo: VkPhysicalDeviceExternalTensorInfoARM,
) -> object:
    _pExternalTensorProperties = VkExternalTensorPropertiesARM()
    instance.vkGetPhysicalDeviceExternalTensorPropertiesARM(physicalDevice, pExternalTensorInfo, _pExternalTensorProperties)
    return _pExternalTensorProperties

def vkCreateDataGraphPipelinesARM(
    device: Device,
    deferredOperation: VkDeferredOperationKHR,
    pipelineCache: VkPipelineCache,
    pCreateInfos: list[VkDataGraphPipelineCreateInfoARM],
    pAllocator: VkAllocationCallbacks,
) -> list:
    _lens = {len(a) for a in (pCreateInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCreateDataGraphPipelinesARM: pCreateInfos must have the same length')
    createInfoCount = _lens.pop() if _lens else 0
    _pCreateInfos = (VkDataGraphPipelineCreateInfoARM * createInfoCount)(*pCreateInfos) if pCreateInfos is not None else None
    _pPipelines = (VkPipeline * createInfoCount)()
    check(device.vkCreateDataGraphPipelinesARM(deferredOperation, pipelineCache, createInfoCount, _pCreateInfos, pAllocator, _pPipelines), (0, 1000297000), 'vkCreateDataGraphPipelinesARM')
    return list(_pPipelines)

def vkCreateDataGraphPipelineSessionARM(
    device: Device,
    pCreateInfo: VkDataGraphPipelineSessionCreateInfoARM,
    pAllocator: VkAllocationCallbacks,
) -> VkDataGraphPipelineSessionARM:
    pSession = VkDataGraphPipelineSessionARM()
    check(
        device.vkCreateDataGraphPipelineSessionARM(
            pCreateInfo,
            pAllocator,
            pSession,
        ), (0,), 'vkCreateDataGraphPipelineSessionARM'
    )
    return pSession

def vkGetDataGraphPipelineSessionBindPointRequirementsARM(
    device: Device,
    pInfo: VkDataGraphPipelineSessionBindPointRequirementsInfoARM,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetDataGraphPipelineSessionBindPointRequirementsARM(pInfo, _count, None), (0, 5), 'vkGetDataGraphPipelineSessionBindPointRequirementsARM')
        if _count.value == 0:
            return []
        _items = (VkDataGraphPipelineSessionBindPointRequirementARM * _count.value)()
        if check(device.vkGetDataGraphPipelineSessionBindPointRequirementsARM(pInfo, _count, _items), (0, 5), 'vkGetDataGraphPipelineSessionBindPointRequirementsARM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDataGraphPipelineSessionMemoryRequirementsARM(
    device: Device,
    pInfo: VkDataGraphPipelineSessionMemoryRequirementsInfoARM,
) -> object:
    _pMemoryRequirements = VkMemoryRequirements2()
    device.vkGetDataGraphPipelineSessionMemoryRequirementsARM(pInfo, _pMemoryRequirements)
    return _pMemoryRequirements

def vkBindDataGraphPipelineSessionMemoryARM(
    device: Device,
    pBindInfos: list[VkBindDataGraphPipelineSessionMemoryInfoARM],
) -> int:
    _lens = {len(a) for a in (pBindInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkBindDataGraphPipelineSessionMemoryARM: pBindInfos must have the same length')
    bindInfoCount = _lens.pop() if _lens else 0
    _pBindInfos = (VkBindDataGraphPipelineSessionMemoryInfoARM * bindInfoCount)(*pBindInfos) if pBindInfos is not None else None
    return check(device.vkBindDataGraphPipelineSessionMemoryARM(bindInfoCount, _pBindInfos), (0,), 'vkBindDataGraphPipelineSessionMemoryARM')

def vkDestroyDataGraphPipelineSessionARM(
    device: Device,
    session: VkDataGraphPipelineSessionARM,
    pAllocator: VkAllocationCallbacks,
):
    device.vkDestroyDataGraphPipelineSessionARM(
        session,
        pAllocator,
    )

def vkCmdDispatchDataGraphARM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    session: VkDataGraphPipelineSessionARM,
    pInfo: VkDataGraphPipelineDispatchInfoARM,
):
    device.vkCmdDispatchDataGraphARM(
        commandBuffer,
        session,
        pInfo,
    )

def vkGetDataGraphPipelineAvailablePropertiesARM(
    device: Device,
    pPipelineInfo: VkDataGraphPipelineInfoARM,
) -> list:
    _count = c_uint32(0)
    while True:
        check(device.vkGetDataGraphPipelineAvailablePropertiesARM(pPipelineInfo, _count, None), (0, 5), 'vkGetDataGraphPipelineAvailablePropertiesARM')
        if _count.value == 0:
            return []
        _items = (c_int32 * _count.value)()
        if check(device.vkGetDataGraphPipelineAvailablePropertiesARM(pPipelineInfo, _count, _items), (0, 5), 'vkGetDataGraphPipelineAvailablePropertiesARM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetDataGraphPipelinePropertiesARM(
    device: Device,
    pPipelineInfo: VkDataGraphPipelineInfoARM,
    propertiesCount: c_uint32,
    pProperties: VkDataGraphPipelinePropertyQueryResultARM,
) -> int:
    return check(
        device.vkGetDataGraphPipelinePropertiesARM(
            pPipelineInfo,
            propertiesCount,
            pProperties,
        ), (0, 5), 'vkGetDataGraphPipelinePropertiesARM'
    )

def vkGetPhysicalDeviceQueueFamilyDataGraphPropertiesARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceQueueFamilyDataGraphPropertiesARM(physicalDevice, queueFamilyIndex, _count, None), (0, 5), 'vkGetPhysicalDeviceQueueFamilyDataGraphPropertiesARM')
        if _count.value == 0:
            return []
        _items = (VkQueueFamilyDataGraphPropertiesARM * _count.value)()
        if check(instance.vkGetPhysicalDeviceQueueFamilyDataGraphPropertiesARM(physicalDevice, queueFamilyIndex, _count, _items), (0, 5), 'vkGetPhysicalDeviceQueueFamilyDataGraphPropertiesARM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceQueueFamilyDataGraphProcessingEnginePropertiesARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pQueueFamilyDataGraphProcessingEngineInfo: VkPhysicalDeviceQueueFamilyDataGraphProcessingEngineInfoARM,
) -> object:
    _pQueueFamilyDataGraphProcessingEngineProperties = VkQueueFamilyDataGraphProcessingEnginePropertiesARM()
    instance.vkGetPhysicalDeviceQueueFamilyDataGraphProcessingEnginePropertiesARM(physicalDevice, pQueueFamilyDataGraphProcessingEngineInfo, _pQueueFamilyDataGraphProcessingEngineProperties)
    return _pQueueFamilyDataGraphProcessingEngineProperties

def vkGetNativeBufferPropertiesOHOS(
    device: Device,
    buffer: object,
) -> object:
    _pProperties = VkNativeBufferPropertiesOHOS()
    _res = check(device.vkGetNativeBufferPropertiesOHOS(buffer, _pProperties), (0,), 'vkGetNativeBufferPropertiesOHOS')
    return _pProperties

def vkGetMemoryNativeBufferOHOS(
    device: Device,
    pInfo: VkMemoryGetNativeBufferInfoOHOS,
    pBuffer: object,
) -> int:
    return check(
        device.vkGetMemoryNativeBufferOHOS(
            pInfo,
            pBuffer,
        ), (0,), 'vkGetMemoryNativeBufferOHOS'
    )

def vkGetSwapchainGrallocUsageOHOS(
    device: Device,
    format: c_int32,
    imageUsage: c_uint32,
) -> object:
    _grallocUsage = c_uint64()
    _res = check(device.vkGetSwapchainGrallocUsageOHOS(format, imageUsage, _grallocUsage), (0,), 'vkGetSwapchainGrallocUsageOHOS')
    return _grallocUsage.value

def vkAcquireImageOHOS(
    device: Device,
    image: VkImage,
    nativeFenceFd: c_int32,
    semaphore: VkSemaphore,
    fence: VkFence,
) -> int:
    return check(
        device.vkAcquireImageOHOS(
            image,
            nativeFenceFd,
            semaphore,
            fence,
        ), (0,), 'vkAcquireImageOHOS'
    )

def vkQueueSignalReleaseImageOHOS(
    device: Device,
    queue: VkQueue,
    pWaitSemaphores: list[VkSemaphore],
    image: VkImage,
    pNativeFenceFd: c_int32,
) -> int:
    _lens = {len(a) for a in (pWaitSemaphores,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkQueueSignalReleaseImageOHOS: pWaitSemaphores must have the same length')
    waitSemaphoreCount = _lens.pop() if _lens else 0
    _pWaitSemaphores = (VkSemaphore * waitSemaphoreCount)(*pWaitSemaphores) if pWaitSemaphores is not None else None
    return check(device.vkQueueSignalReleaseImageOHOS(queue, waitSemaphoreCount, _pWaitSemaphores, image, pNativeFenceFd), (0,), 'vkQueueSignalReleaseImageOHOS')

def vkQueueSetPerfHintQCOM(
    device: Device,
    queue: VkQueue,
    pPerfHintInfo: VkPerfHintInfoQCOM,
) -> int:
    return check(
        device.vkQueueSetPerfHintQCOM(
            queue,
            pPerfHintInfo,
        ), (0,), 'vkQueueSetPerfHintQCOM'
    )

def vkEnumeratePhysicalDeviceQueueFamilyPerformanceCountersByRegionARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    pCounterDescriptions: VkPerformanceCounterDescriptionARM,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkEnumeratePhysicalDeviceQueueFamilyPerformanceCountersByRegionARM(physicalDevice, queueFamilyIndex, _count, None, pCounterDescriptions), (0, 5), 'vkEnumeratePhysicalDeviceQueueFamilyPerformanceCountersByRegionARM')
        if _count.value == 0:
            return []
        _items = (VkPerformanceCounterARM * _count.value)()
        if check(instance.vkEnumeratePhysicalDeviceQueueFamilyPerformanceCountersByRegionARM(physicalDevice, queueFamilyIndex, _count, _items, pCounterDescriptions), (0, 5), 'vkEnumeratePhysicalDeviceQueueFamilyPerformanceCountersByRegionARM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkCmdSetComputeOccupancyPriorityNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pParameters: VkComputeOccupancyPriorityParametersNV,
):
    device.vkCmdSetComputeOccupancyPriorityNV(
        commandBuffer,
        pParameters,
    )

def vkWriteSamplerDescriptorsEXT(
    device: Device,
    pSamplers: list[VkSamplerCreateInfo],
    pDescriptors: list[VkHostAddressRangeEXT],
) -> int:
    _lens = {len(a) for a in (pSamplers, pDescriptors,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkWriteSamplerDescriptorsEXT: pSamplers, pDescriptors must have the same length')
    samplerCount = _lens.pop() if _lens else 0
    _pSamplers = (VkSamplerCreateInfo * samplerCount)(*pSamplers) if pSamplers is not None else None
    _pDescriptors = (VkHostAddressRangeEXT * samplerCount)(*pDescriptors) if pDescriptors is not None else None
    return check(device.vkWriteSamplerDescriptorsEXT(samplerCount, _pSamplers, _pDescriptors), (0,), 'vkWriteSamplerDescriptorsEXT')

def vkWriteResourceDescriptorsEXT(
    device: Device,
    pResources: list[VkResourceDescriptorInfoEXT],
    pDescriptors: list[VkHostAddressRangeEXT],
) -> int:
    _lens = {len(a) for a in (pResources, pDescriptors,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkWriteResourceDescriptorsEXT: pResources, pDescriptors must have the same length')
    resourceCount = _lens.pop() if _lens else 0
    _pResources = (VkResourceDescriptorInfoEXT * resourceCount)(*pResources) if pResources is not None else None
    _pDescriptors = (VkHostAddressRangeEXT * resourceCount)(*pDescriptors) if pDescriptors is not None else None
    return check(device.vkWriteResourceDescriptorsEXT(resourceCount, _pResources, _pDescriptors), (0,), 'vkWriteResourceDescriptorsEXT')

def vkCmdBindSamplerHeapEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBindInfo: VkBindHeapInfoEXT,
):
    device.vkCmdBindSamplerHeapEXT(
        commandBuffer,
        pBindInfo,
    )

def vkCmdBindResourceHeapEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pBindInfo: VkBindHeapInfoEXT,
):
    device.vkCmdBindResourceHeapEXT(
        commandBuffer,
        pBindInfo,
    )

def vkCmdPushDataEXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pPushDataInfo: VkPushDataInfoEXT,
):
    device.vkCmdPushDataEXT(
        commandBuffer,
        pPushDataInfo,
    )

def vkRegisterCustomBorderColorEXT(
    device: Device,
    pBorderColor: VkSamplerCustomBorderColorCreateInfoEXT,
    requestIndex: c_uint32,
) -> object:
    _pIndex = c_uint32()
    _res = check(device.vkRegisterCustomBorderColorEXT(pBorderColor, requestIndex, _pIndex), (0,), 'vkRegisterCustomBorderColorEXT')
    return _pIndex.value

def vkUnregisterCustomBorderColorEXT(
    device: Device,
    index: c_uint32,
):
    device.vkUnregisterCustomBorderColorEXT(
        index,
    )

def vkGetImageOpaqueCaptureDataEXT(
    device: Device,
    pImages: list[VkImage],
) -> list:
    _lens = {len(a) for a in (pImages,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkGetImageOpaqueCaptureDataEXT: pImages must have the same length')
    imageCount = _lens.pop() if _lens else 0
    _pImages = (VkImage * imageCount)(*pImages) if pImages is not None else None
    _pDatas = (VkHostAddressRangeEXT * imageCount)()
    check(device.vkGetImageOpaqueCaptureDataEXT(imageCount, _pImages, _pDatas), (0,), 'vkGetImageOpaqueCaptureDataEXT')
    return list(_pDatas)

def vkGetPhysicalDeviceDescriptorSizeEXT(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    descriptorType: c_int32,
) -> c_uint64:
    return instance.vkGetPhysicalDeviceDescriptorSizeEXT(
        physicalDevice,
        descriptorType,
    )

def vkGetTensorOpaqueCaptureDataARM(
    device: Device,
    pTensors: list[VkTensorARM],
) -> list:
    _lens = {len(a) for a in (pTensors,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkGetTensorOpaqueCaptureDataARM: pTensors must have the same length')
    tensorCount = _lens.pop() if _lens else 0
    _pTensors = (VkTensorARM * tensorCount)(*pTensors) if pTensors is not None else None
    _pDatas = (VkHostAddressRangeEXT * tensorCount)()
    check(device.vkGetTensorOpaqueCaptureDataARM(tensorCount, _pTensors, _pDatas), (0,), 'vkGetTensorOpaqueCaptureDataARM')
    return list(_pDatas)

def vkCmdCopyMemoryKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyMemoryInfo: VkCopyDeviceMemoryInfoKHR,
):
    device.vkCmdCopyMemoryKHR(
        commandBuffer,
        pCopyMemoryInfo,
    )

def vkCmdCopyMemoryToImageKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyMemoryInfo: VkCopyDeviceMemoryImageInfoKHR,
):
    device.vkCmdCopyMemoryToImageKHR(
        commandBuffer,
        pCopyMemoryInfo,
    )

def vkCmdCopyImageToMemoryKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pCopyMemoryInfo: VkCopyDeviceMemoryImageInfoKHR,
):
    device.vkCmdCopyImageToMemoryKHR(
        commandBuffer,
        pCopyMemoryInfo,
    )

def vkCmdUpdateMemoryKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDstRange: VkDeviceAddressRangeKHR,
    dstFlags: c_uint32,
    dataSize: c_uint64,
    pData: c_void_p,
):
    device.vkCmdUpdateMemoryKHR(
        commandBuffer,
        pDstRange,
        dstFlags,
        dataSize,
        pData,
    )

def vkCmdFillMemoryKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDstRange: VkDeviceAddressRangeKHR,
    dstFlags: c_uint32,
    data: c_uint32,
):
    device.vkCmdFillMemoryKHR(
        commandBuffer,
        pDstRange,
        dstFlags,
        data,
    )

def vkCmdCopyQueryPoolResultsToMemoryKHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    queryPool: VkQueryPool,
    firstQuery: c_uint32,
    queryCount: c_uint32,
    pDstRange: VkStridedDeviceAddressRangeKHR,
    dstFlags: c_uint32,
    queryResultFlags: c_uint32,
):
    device.vkCmdCopyQueryPoolResultsToMemoryKHR(
        commandBuffer,
        queryPool,
        firstQuery,
        queryCount,
        pDstRange,
        dstFlags,
        queryResultFlags,
    )

def vkCmdBeginConditionalRendering2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pConditionalRenderingBegin: VkConditionalRenderingBeginInfo2EXT,
):
    device.vkCmdBeginConditionalRendering2EXT(
        commandBuffer,
        pConditionalRenderingBegin,
    )

def vkCmdBindTransformFeedbackBuffers2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstBinding: c_uint32,
    pBindingInfos: list[VkBindTransformFeedbackBuffer2InfoEXT],
):
    _lens = {len(a) for a in (pBindingInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindTransformFeedbackBuffers2EXT: pBindingInfos must have the same length')
    bindingCount = _lens.pop() if _lens else 0
    _pBindingInfos = (VkBindTransformFeedbackBuffer2InfoEXT * bindingCount)(*pBindingInfos) if pBindingInfos is not None else None
    device.vkCmdBindTransformFeedbackBuffers2EXT(commandBuffer, firstBinding, bindingCount, _pBindingInfos)

def vkCmdBeginTransformFeedback2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstCounterRange: c_uint32,
    pCounterInfos: list[VkBindTransformFeedbackBuffer2InfoEXT],
):
    _lens = {len(a) for a in (pCounterInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBeginTransformFeedback2EXT: pCounterInfos must have the same length')
    counterRangeCount = _lens.pop() if _lens else 0
    _pCounterInfos = (VkBindTransformFeedbackBuffer2InfoEXT * counterRangeCount)(*pCounterInfos) if pCounterInfos is not None else None
    device.vkCmdBeginTransformFeedback2EXT(commandBuffer, firstCounterRange, counterRangeCount, _pCounterInfos)

def vkCmdEndTransformFeedback2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstCounterRange: c_uint32,
    pCounterInfos: list[VkBindTransformFeedbackBuffer2InfoEXT],
):
    _lens = {len(a) for a in (pCounterInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdEndTransformFeedback2EXT: pCounterInfos must have the same length')
    counterRangeCount = _lens.pop() if _lens else 0
    _pCounterInfos = (VkBindTransformFeedbackBuffer2InfoEXT * counterRangeCount)(*pCounterInfos) if pCounterInfos is not None else None
    device.vkCmdEndTransformFeedback2EXT(commandBuffer, firstCounterRange, counterRangeCount, _pCounterInfos)

def vkCmdDrawIndirectByteCount2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    instanceCount: c_uint32,
    firstInstance: c_uint32,
    pCounterInfo: VkBindTransformFeedbackBuffer2InfoEXT,
    counterOffset: c_uint32,
    vertexStride: c_uint32,
):
    device.vkCmdDrawIndirectByteCount2EXT(
        commandBuffer,
        instanceCount,
        firstInstance,
        pCounterInfo,
        counterOffset,
        vertexStride,
    )

def vkCmdWriteMarkerToMemoryAMD(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkMemoryMarkerInfoAMD,
):
    device.vkCmdWriteMarkerToMemoryAMD(
        commandBuffer,
        pInfo,
    )

def vkCmdBindIndexBuffer3KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkBindIndexBuffer3InfoKHR,
):
    device.vkCmdBindIndexBuffer3KHR(
        commandBuffer,
        pInfo,
    )

def vkCmdBindVertexBuffers3KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    firstBinding: c_uint32,
    pBindingInfos: list[VkBindVertexBuffer3InfoKHR],
):
    _lens = {len(a) for a in (pBindingInfos,) if a is not None}
    if len(_lens) > 1:
        raise ValueError('vkCmdBindVertexBuffers3KHR: pBindingInfos must have the same length')
    bindingCount = _lens.pop() if _lens else 0
    _pBindingInfos = (VkBindVertexBuffer3InfoKHR * bindingCount)(*pBindingInfos) if pBindingInfos is not None else None
    device.vkCmdBindVertexBuffers3KHR(commandBuffer, firstBinding, bindingCount, _pBindingInfos)

def vkCmdDrawIndirect2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDrawIndirect2InfoKHR,
):
    device.vkCmdDrawIndirect2KHR(
        commandBuffer,
        pInfo,
    )

def vkCmdDrawIndexedIndirect2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDrawIndirect2InfoKHR,
):
    device.vkCmdDrawIndexedIndirect2KHR(
        commandBuffer,
        pInfo,
    )

def vkCmdDrawIndirectCount2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDrawIndirectCount2InfoKHR,
):
    device.vkCmdDrawIndirectCount2KHR(
        commandBuffer,
        pInfo,
    )

def vkCmdDrawIndexedIndirectCount2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDrawIndirectCount2InfoKHR,
):
    device.vkCmdDrawIndexedIndirectCount2KHR(
        commandBuffer,
        pInfo,
    )

def vkCmdDrawMeshTasksIndirect2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDrawIndirect2InfoKHR,
):
    device.vkCmdDrawMeshTasksIndirect2EXT(
        commandBuffer,
        pInfo,
    )

def vkCmdDrawMeshTasksIndirectCount2EXT(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDrawIndirectCount2InfoKHR,
):
    device.vkCmdDrawMeshTasksIndirectCount2EXT(
        commandBuffer,
        pInfo,
    )

def vkCmdDispatchIndirect2KHR(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pInfo: VkDispatchIndirect2InfoKHR,
):
    device.vkCmdDispatchIndirect2KHR(
        commandBuffer,
        pInfo,
    )

def vkCreateAccelerationStructure2KHR(
    device: Device,
    pCreateInfo: VkAccelerationStructureCreateInfo2KHR,
    pAllocator: VkAllocationCallbacks,
) -> VkAccelerationStructureKHR:
    pAccelerationStructure = VkAccelerationStructureKHR()
    check(
        device.vkCreateAccelerationStructure2KHR(
            pCreateInfo,
            pAllocator,
            pAccelerationStructure,
        ), (0,), 'vkCreateAccelerationStructure2KHR'
    )
    return pAccelerationStructure

def vkGetPhysicalDeviceQueueFamilyDataGraphEngineOperationPropertiesARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    pQueueFamilyDataGraphProperties: VkQueueFamilyDataGraphPropertiesARM,
) -> object:
    _pProperties = VkBaseOutStructure()
    _res = check(instance.vkGetPhysicalDeviceQueueFamilyDataGraphEngineOperationPropertiesARM(physicalDevice, queueFamilyIndex, pQueueFamilyDataGraphProperties, _pProperties), (0,), 'vkGetPhysicalDeviceQueueFamilyDataGraphEngineOperationPropertiesARM')
    return _pProperties

def vkCmdSetDispatchParametersARM(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pDispatchParameters: VkDispatchParametersARM,
):
    device.vkCmdSetDispatchParametersARM(
        commandBuffer,
        pDispatchParameters,
    )

def vkGetPhysicalDeviceQueueFamilyDataGraphOpticalFlowImageFormatsARM(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    queueFamilyIndex: c_uint32,
    pQueueFamilyDataGraphProperties: VkQueueFamilyDataGraphPropertiesARM,
    pOpticalFlowImageFormatInfo: VkDataGraphOpticalFlowImageFormatInfoARM,
) -> list:
    _count = c_uint32(0)
    while True:
        check(instance.vkGetPhysicalDeviceQueueFamilyDataGraphOpticalFlowImageFormatsARM(physicalDevice, queueFamilyIndex, pQueueFamilyDataGraphProperties, pOpticalFlowImageFormatInfo, _count, None), (0, 5), 'vkGetPhysicalDeviceQueueFamilyDataGraphOpticalFlowImageFormatsARM')
        if _count.value == 0:
            return []
        _items = (VkDataGraphOpticalFlowImageFormatPropertiesARM * _count.value)()
        if check(instance.vkGetPhysicalDeviceQueueFamilyDataGraphOpticalFlowImageFormatsARM(physicalDevice, queueFamilyIndex, pQueueFamilyDataGraphProperties, pOpticalFlowImageFormatInfo, _count, _items), (0, 5), 'vkGetPhysicalDeviceQueueFamilyDataGraphOpticalFlowImageFormatsARM') != 5:   # 5 = VK_INCOMPLETE: count changed, retry
            return list(_items)[:_count.value]

def vkGetPhysicalDeviceInternalHandleNV(
    instance: Instance,
    physicalDevice: VkPhysicalDevice,
    pHandle: object,
):
    instance.vkGetPhysicalDeviceInternalHandleNV(
        physicalDevice,
        pHandle,
    )

def vkGetDeviceInternalHandleNV(
    device: Device,
    pHandle: object,
):
    device.vkGetDeviceInternalHandleNV(
        pHandle,
    )

def vkGetQueueInternalHandleNV(
    device: Device,
    queue: VkQueue,
    pHandle: object,
):
    device.vkGetQueueInternalHandleNV(
        queue,
        pHandle,
    )

def vkGetCommandBufferInternalHandleNV(
    device: Device,
    commandBuffer: VkCommandBuffer,
    pHandle: object,
):
    device.vkGetCommandBufferInternalHandleNV(
        commandBuffer,
        pHandle,
    )

vkResetQueryPoolEXT = vkResetQueryPool
vkGetRenderingAreaGranularityKHR = vkGetRenderingAreaGranularity
vkGetPhysicalDeviceFeatures2KHR = vkGetPhysicalDeviceFeatures2
vkGetPhysicalDeviceProperties2KHR = vkGetPhysicalDeviceProperties2
vkGetPhysicalDeviceFormatProperties2KHR = vkGetPhysicalDeviceFormatProperties2
vkGetPhysicalDeviceImageFormatProperties2KHR = vkGetPhysicalDeviceImageFormatProperties2
vkGetPhysicalDeviceQueueFamilyProperties2KHR = vkGetPhysicalDeviceQueueFamilyProperties2
vkGetPhysicalDeviceMemoryProperties2KHR = vkGetPhysicalDeviceMemoryProperties2
vkGetPhysicalDeviceSparseImageFormatProperties2KHR = vkGetPhysicalDeviceSparseImageFormatProperties2
vkCmdPushDescriptorSetKHR = vkCmdPushDescriptorSet
vkTrimCommandPoolKHR = vkTrimCommandPool
vkGetPhysicalDeviceExternalBufferPropertiesKHR = vkGetPhysicalDeviceExternalBufferProperties
vkGetPhysicalDeviceExternalSemaphorePropertiesKHR = vkGetPhysicalDeviceExternalSemaphoreProperties
vkGetPhysicalDeviceExternalFencePropertiesKHR = vkGetPhysicalDeviceExternalFenceProperties
vkEnumeratePhysicalDeviceGroupsKHR = vkEnumeratePhysicalDeviceGroups
vkGetDeviceGroupPeerMemoryFeaturesKHR = vkGetDeviceGroupPeerMemoryFeatures
vkBindBufferMemory2KHR = vkBindBufferMemory2
vkBindImageMemory2KHR = vkBindImageMemory2
vkCmdSetDeviceMaskKHR = vkCmdSetDeviceMask
vkCmdDispatchBaseKHR = vkCmdDispatchBase
vkCreateDescriptorUpdateTemplateKHR = vkCreateDescriptorUpdateTemplate
vkDestroyDescriptorUpdateTemplateKHR = vkDestroyDescriptorUpdateTemplate
vkUpdateDescriptorSetWithTemplateKHR = vkUpdateDescriptorSetWithTemplate
vkCmdPushDescriptorSetWithTemplateKHR = vkCmdPushDescriptorSetWithTemplate
vkGetBufferMemoryRequirements2KHR = vkGetBufferMemoryRequirements2
vkGetImageMemoryRequirements2KHR = vkGetImageMemoryRequirements2
vkGetImageSparseMemoryRequirements2KHR = vkGetImageSparseMemoryRequirements2
vkGetDeviceBufferMemoryRequirementsKHR = vkGetDeviceBufferMemoryRequirements
vkGetDeviceImageMemoryRequirementsKHR = vkGetDeviceImageMemoryRequirements
vkGetDeviceImageSparseMemoryRequirementsKHR = vkGetDeviceImageSparseMemoryRequirements
vkCreateSamplerYcbcrConversionKHR = vkCreateSamplerYcbcrConversion
vkDestroySamplerYcbcrConversionKHR = vkDestroySamplerYcbcrConversion
vkGetDescriptorSetLayoutSupportKHR = vkGetDescriptorSetLayoutSupport
vkGetPhysicalDeviceCalibrateableTimeDomainsEXT = vkGetPhysicalDeviceCalibrateableTimeDomainsKHR
vkGetCalibratedTimestampsEXT = vkGetCalibratedTimestampsKHR
vkCreateRenderPass2KHR = vkCreateRenderPass2
vkCmdBeginRenderPass2KHR = vkCmdBeginRenderPass2
vkCmdNextSubpass2KHR = vkCmdNextSubpass2
vkCmdEndRenderPass2KHR = vkCmdEndRenderPass2
vkGetSemaphoreCounterValueKHR = vkGetSemaphoreCounterValue
vkWaitSemaphoresKHR = vkWaitSemaphores
vkSignalSemaphoreKHR = vkSignalSemaphore
vkCmdDrawIndirectCountKHR = vkCmdDrawIndirectCount
vkCmdDrawIndirectCountAMD = vkCmdDrawIndirectCount
vkCmdDrawIndexedIndirectCountKHR = vkCmdDrawIndexedIndirectCount
vkCmdDrawIndexedIndirectCountAMD = vkCmdDrawIndexedIndirectCount
vkGetRayTracingShaderGroupHandlesNV = vkGetRayTracingShaderGroupHandlesKHR
vkGetBufferOpaqueCaptureAddressKHR = vkGetBufferOpaqueCaptureAddress
vkGetBufferDeviceAddressKHR = vkGetBufferDeviceAddress
vkGetBufferDeviceAddressEXT = vkGetBufferDeviceAddress
vkGetDeviceMemoryOpaqueCaptureAddressKHR = vkGetDeviceMemoryOpaqueCaptureAddress
vkCmdSetLineStippleKHR = vkCmdSetLineStipple
vkCmdSetLineStippleEXT = vkCmdSetLineStipple
vkGetPhysicalDeviceToolPropertiesEXT = vkGetPhysicalDeviceToolProperties
vkCmdSetCullModeEXT = vkCmdSetCullMode
vkCmdSetFrontFaceEXT = vkCmdSetFrontFace
vkCmdSetPrimitiveTopologyEXT = vkCmdSetPrimitiveTopology
vkCmdSetViewportWithCountEXT = vkCmdSetViewportWithCount
vkCmdSetScissorWithCountEXT = vkCmdSetScissorWithCount
vkCmdBindIndexBuffer2KHR = vkCmdBindIndexBuffer2
vkCmdBindVertexBuffers2EXT = vkCmdBindVertexBuffers2
vkCmdSetDepthTestEnableEXT = vkCmdSetDepthTestEnable
vkCmdSetDepthWriteEnableEXT = vkCmdSetDepthWriteEnable
vkCmdSetDepthCompareOpEXT = vkCmdSetDepthCompareOp
vkCmdSetDepthBoundsTestEnableEXT = vkCmdSetDepthBoundsTestEnable
vkCmdSetStencilTestEnableEXT = vkCmdSetStencilTestEnable
vkCmdSetStencilOpEXT = vkCmdSetStencilOp
vkCmdSetRasterizerDiscardEnableEXT = vkCmdSetRasterizerDiscardEnable
vkCmdSetDepthBiasEnableEXT = vkCmdSetDepthBiasEnable
vkCmdSetPrimitiveRestartEnableEXT = vkCmdSetPrimitiveRestartEnable
vkCreatePrivateDataSlotEXT = vkCreatePrivateDataSlot
vkDestroyPrivateDataSlotEXT = vkDestroyPrivateDataSlot
vkSetPrivateDataEXT = vkSetPrivateData
vkGetPrivateDataEXT = vkGetPrivateData
vkCmdCopyBuffer2KHR = vkCmdCopyBuffer2
vkCmdCopyImage2KHR = vkCmdCopyImage2
vkCmdBlitImage2KHR = vkCmdBlitImage2
vkCmdCopyBufferToImage2KHR = vkCmdCopyBufferToImage2
vkCmdCopyImageToBuffer2KHR = vkCmdCopyImageToBuffer2
vkCmdResolveImage2KHR = vkCmdResolveImage2
vkCmdSetEvent2KHR = vkCmdSetEvent2
vkCmdResetEvent2KHR = vkCmdResetEvent2
vkCmdWaitEvents2KHR = vkCmdWaitEvents2
vkCmdPipelineBarrier2KHR = vkCmdPipelineBarrier2
vkQueueSubmit2KHR = vkQueueSubmit2
vkCmdWriteTimestamp2KHR = vkCmdWriteTimestamp2
vkCopyMemoryToImageEXT = vkCopyMemoryToImage
vkCopyImageToMemoryEXT = vkCopyImageToMemory
vkCopyImageToImageEXT = vkCopyImageToImage
vkTransitionImageLayoutEXT = vkTransitionImageLayout
vkCmdBeginRenderingKHR = vkCmdBeginRendering
vkCmdEndRendering2EXT = vkCmdEndRendering2KHR
vkCmdEndRenderingKHR = vkCmdEndRendering
vkGetImageSubresourceLayout2KHR = vkGetImageSubresourceLayout2
vkGetImageSubresourceLayout2EXT = vkGetImageSubresourceLayout2
vkReleaseSwapchainImagesEXT = vkReleaseSwapchainImagesKHR
vkGetDeviceImageSubresourceLayoutKHR = vkGetDeviceImageSubresourceLayout
vkMapMemory2KHR = vkMapMemory2
vkUnmapMemory2KHR = vkUnmapMemory2
vkCmdBindDescriptorSets2KHR = vkCmdBindDescriptorSets2
vkCmdPushConstants2KHR = vkCmdPushConstants2
vkCmdPushDescriptorSet2KHR = vkCmdPushDescriptorSet2
vkCmdPushDescriptorSetWithTemplate2KHR = vkCmdPushDescriptorSetWithTemplate2
vkCmdSetRenderingAttachmentLocationsKHR = vkCmdSetRenderingAttachmentLocations
vkCmdSetRenderingInputAttachmentIndicesKHR = vkCmdSetRenderingInputAttachmentIndices
vkGetPhysicalDeviceCooperativeVectorPropertiesNV = vkGetPhysicalDeviceCooperativeVectorPropertiesEXT
vkConvertCooperativeVectorMatrixNV = vkConvertCooperativeVectorMatrixEXT
vkCmdConvertCooperativeVectorMatrixNV = vkCmdConvertCooperativeVectorMatrixEXT
