
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from .handles import *
from .types import *
from .node import Node
from .wrapper import Instance, Device      # hand-written roots, re-exported
from . import commands_wrp as _cw


class AccelerationStructureKHR(Node, VkAccelerationStructureKHR):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateAccelerationStructureKHR(device, pCreateInfo, pAllocator)
        VkAccelerationStructureKHR.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkAccelerationStructureKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyAccelerationStructureKHR(self._parent, self, self._alloc)


class AccelerationStructureNV(Node, VkAccelerationStructureNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateAccelerationStructureNV(device, pCreateInfo, pAllocator)
        VkAccelerationStructureNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkAccelerationStructureNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyAccelerationStructureNV(self._parent, self, self._alloc)


class Buffer(Node, VkBuffer):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateBuffer(device, pCreateInfo, pAllocator)
        VkBuffer.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkBuffer.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyBuffer(self._parent, self, self._alloc)


class BufferCollectionFUCHSIA(Node, VkBufferCollectionFUCHSIA):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateBufferCollectionFUCHSIA(device, pCreateInfo, pAllocator)
        VkBufferCollectionFUCHSIA.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkBufferCollectionFUCHSIA.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyBufferCollectionFUCHSIA(self._parent, self, self._alloc)


class BufferView(Node, VkBufferView):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateBufferView(device, pCreateInfo, pAllocator)
        VkBufferView.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkBufferView.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyBufferView(self._parent, self, self._alloc)


class CommandBuffer(Node, VkCommandBuffer):
    def __init__(self, *a, **k):
        raise TypeError('use CommandBuffer.allocate(pool, allocate_info)')

    @classmethod
    def allocate(cls, pool, allocate_info):
        # pool must be the pool object (the parent), not a raw handle
        raw = _cw.vkAllocateCommandBuffers(pool._parent, allocate_info)
        return [cls.adopt(pool, h.value) for h in raw]

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkCommandBuffer.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        self._parent._parent.vkFreeCommandBuffers(self._parent, 1, (VkCommandBuffer * 1)(self))


class CommandPool(Node, VkCommandPool):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateCommandPool(device, pCreateInfo, pAllocator)
        VkCommandPool.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkCommandPool.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyCommandPool(self._parent, self, self._alloc)


class CuFunctionNVX(Node, VkCuFunctionNVX):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateCuFunctionNVX(device, pCreateInfo, pAllocator)
        VkCuFunctionNVX.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkCuFunctionNVX.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyCuFunctionNVX(self._parent, self, self._alloc)


class CuModuleNVX(Node, VkCuModuleNVX):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateCuModuleNVX(device, pCreateInfo, pAllocator)
        VkCuModuleNVX.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkCuModuleNVX.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyCuModuleNVX(self._parent, self, self._alloc)


class CudaFunctionNV(Node, VkCudaFunctionNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateCudaFunctionNV(device, pCreateInfo, pAllocator)
        VkCudaFunctionNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkCudaFunctionNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyCudaFunctionNV(self._parent, self, self._alloc)


class CudaModuleNV(Node, VkCudaModuleNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateCudaModuleNV(device, pCreateInfo, pAllocator)
        VkCudaModuleNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkCudaModuleNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyCudaModuleNV(self._parent, self, self._alloc)


class DataGraphPipelineSessionARM(Node, VkDataGraphPipelineSessionARM):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateDataGraphPipelineSessionARM(device, pCreateInfo, pAllocator)
        VkDataGraphPipelineSessionARM.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDataGraphPipelineSessionARM.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDataGraphPipelineSessionARM(self._parent, self, self._alloc)


class DebugReportCallbackEXT(Node, VkDebugReportCallbackEXT):
    def __init__(self, instance, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateDebugReportCallbackEXT(instance, pCreateInfo, pAllocator)
        VkDebugReportCallbackEXT.__init__(self, raw.value)
        self._init_node(instance)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDebugReportCallbackEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDebugReportCallbackEXT(self._parent, self, self._alloc)


class DebugUtilsMessengerEXT(Node, VkDebugUtilsMessengerEXT):
    def __init__(self, instance, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateDebugUtilsMessengerEXT(instance, pCreateInfo, pAllocator)
        VkDebugUtilsMessengerEXT.__init__(self, raw.value)
        self._init_node(instance)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDebugUtilsMessengerEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDebugUtilsMessengerEXT(self._parent, self, self._alloc)


class DeferredOperationKHR(Node, VkDeferredOperationKHR):
    def __init__(self, device, pAllocator=None):
        raw = _cw.vkCreateDeferredOperationKHR(device, pAllocator)
        VkDeferredOperationKHR.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDeferredOperationKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDeferredOperationKHR(self._parent, self, self._alloc)


class DescriptorPool(Node, VkDescriptorPool):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateDescriptorPool(device, pCreateInfo, pAllocator)
        VkDescriptorPool.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDescriptorPool.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDescriptorPool(self._parent, self, self._alloc)


class DescriptorSet(Node, VkDescriptorSet):
    def __init__(self, *a, **k):
        raise TypeError('use DescriptorSet.allocate(pool, allocate_info)')

    @classmethod
    def allocate(cls, pool, allocate_info):
        # pool must be the pool object (the parent), not a raw handle
        raw = _cw.vkAllocateDescriptorSets(pool._parent, allocate_info)
        return [cls.adopt(pool, h.value) for h in raw]

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDescriptorSet.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        pass    # freed together with its pool


class DescriptorSetLayout(Node, VkDescriptorSetLayout):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateDescriptorSetLayout(device, pCreateInfo, pAllocator)
        VkDescriptorSetLayout.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDescriptorSetLayout.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDescriptorSetLayout(self._parent, self, self._alloc)


class DescriptorUpdateTemplate(Node, VkDescriptorUpdateTemplate):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateDescriptorUpdateTemplate(device, pCreateInfo, pAllocator)
        VkDescriptorUpdateTemplate.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDescriptorUpdateTemplate.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyDescriptorUpdateTemplate(self._parent, self, self._alloc)


class DeviceMemory(Node, VkDeviceMemory):
    def __init__(self, device, pAllocateInfo, pAllocator=None):
        raw = _cw.vkAllocateMemory(device, pAllocateInfo, pAllocator)
        VkDeviceMemory.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDeviceMemory.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkFreeMemory(self._parent, self, self._alloc)


class DisplayKHR(Node, VkDisplayKHR):
    def __init__(self, *a, **k):
        raise TypeError('DisplayKHR has no single create command: use DisplayKHR.adopt(parent, handle)')

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDisplayKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        pass    # not owned: queues, physical devices, displays, ...


class DisplayModeKHR(Node, VkDisplayModeKHR):
    def __init__(self, *a, **k):
        raise TypeError('DisplayModeKHR has no single create command: use DisplayModeKHR.adopt(parent, handle)')

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkDisplayModeKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        pass    # not owned: queues, physical devices, displays, ...


class Event(Node, VkEvent):
    def __init__(self, device, pCreateInfo=None, pAllocator=None):
        if pCreateInfo is None:
            pCreateInfo = VkEventCreateInfo()
        raw = _cw.vkCreateEvent(device, pCreateInfo, pAllocator)
        VkEvent.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkEvent.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyEvent(self._parent, self, self._alloc)


class ExternalComputeQueueNV(Node, VkExternalComputeQueueNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateExternalComputeQueueNV(device, pCreateInfo, pAllocator)
        VkExternalComputeQueueNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkExternalComputeQueueNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyExternalComputeQueueNV(self._parent, self, self._alloc)


class Fence(Node, VkFence):
    def __init__(self, device, pCreateInfo=None, pAllocator=None):
        if pCreateInfo is None:
            pCreateInfo = VkFenceCreateInfo()
        raw = _cw.vkCreateFence(device, pCreateInfo, pAllocator)
        VkFence.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkFence.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyFence(self._parent, self, self._alloc)


class Framebuffer(Node, VkFramebuffer):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateFramebuffer(device, pCreateInfo, pAllocator)
        VkFramebuffer.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkFramebuffer.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyFramebuffer(self._parent, self, self._alloc)


class GpaSessionAMD(Node, VkGpaSessionAMD):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateGpaSessionAMD(device, pCreateInfo, pAllocator)
        VkGpaSessionAMD.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkGpaSessionAMD.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyGpaSessionAMD(self._parent, self, self._alloc)


class Image(Node, VkImage):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateImage(device, pCreateInfo, pAllocator)
        VkImage.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkImage.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyImage(self._parent, self, self._alloc)


class ImageView(Node, VkImageView):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateImageView(device, pCreateInfo, pAllocator)
        VkImageView.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkImageView.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyImageView(self._parent, self, self._alloc)


class IndirectCommandsLayoutEXT(Node, VkIndirectCommandsLayoutEXT):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateIndirectCommandsLayoutEXT(device, pCreateInfo, pAllocator)
        VkIndirectCommandsLayoutEXT.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkIndirectCommandsLayoutEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyIndirectCommandsLayoutEXT(self._parent, self, self._alloc)


class IndirectCommandsLayoutNV(Node, VkIndirectCommandsLayoutNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateIndirectCommandsLayoutNV(device, pCreateInfo, pAllocator)
        VkIndirectCommandsLayoutNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkIndirectCommandsLayoutNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyIndirectCommandsLayoutNV(self._parent, self, self._alloc)


class IndirectExecutionSetEXT(Node, VkIndirectExecutionSetEXT):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateIndirectExecutionSetEXT(device, pCreateInfo, pAllocator)
        VkIndirectExecutionSetEXT.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkIndirectExecutionSetEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyIndirectExecutionSetEXT(self._parent, self, self._alloc)


class MicromapEXT(Node, VkMicromapEXT):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateMicromapEXT(device, pCreateInfo, pAllocator)
        VkMicromapEXT.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkMicromapEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyMicromapEXT(self._parent, self, self._alloc)


class OpticalFlowSessionNV(Node, VkOpticalFlowSessionNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateOpticalFlowSessionNV(device, pCreateInfo, pAllocator)
        VkOpticalFlowSessionNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkOpticalFlowSessionNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyOpticalFlowSessionNV(self._parent, self, self._alloc)


class PerformanceConfigurationINTEL(Node, VkPerformanceConfigurationINTEL):
    def __init__(self, device, pAcquireInfo):
        raw = _cw.vkAcquirePerformanceConfigurationINTEL(device, pAcquireInfo)
        VkPerformanceConfigurationINTEL.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = None

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPerformanceConfigurationINTEL.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkReleasePerformanceConfigurationINTEL(self._parent, self)


class PhysicalDevice(Node, VkPhysicalDevice):
    def __init__(self, *a, **k):
        raise TypeError('PhysicalDevice has no single create command: use PhysicalDevice.adopt(parent, handle)')

    @classmethod
    def enumerate(cls, instance):
        return [cls.adopt(instance, h.value) for h in _cw.vkEnumeratePhysicalDevices(instance)]

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPhysicalDevice.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        pass    # not owned: queues, physical devices, displays, ...


class Pipeline(Node, VkPipeline):
    def __init__(self, *a, **k):
        raise TypeError('Pipeline has no single create command: use Pipeline.adopt(parent, handle)')

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPipeline.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyPipeline(self._parent, self, self._alloc)


class PipelineBinaryKHR(Node, VkPipelineBinaryKHR):
    def __init__(self, *a, **k):
        raise TypeError('PipelineBinaryKHR has no single create command: use PipelineBinaryKHR.adopt(parent, handle)')

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPipelineBinaryKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyPipelineBinaryKHR(self._parent, self, self._alloc)


class PipelineCache(Node, VkPipelineCache):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreatePipelineCache(device, pCreateInfo, pAllocator)
        VkPipelineCache.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPipelineCache.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyPipelineCache(self._parent, self, self._alloc)


class PipelineLayout(Node, VkPipelineLayout):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreatePipelineLayout(device, pCreateInfo, pAllocator)
        VkPipelineLayout.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPipelineLayout.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyPipelineLayout(self._parent, self, self._alloc)


class PrivateDataSlot(Node, VkPrivateDataSlot):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreatePrivateDataSlot(device, pCreateInfo, pAllocator)
        VkPrivateDataSlot.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkPrivateDataSlot.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyPrivateDataSlot(self._parent, self, self._alloc)


class QueryPool(Node, VkQueryPool):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateQueryPool(device, pCreateInfo, pAllocator)
        VkQueryPool.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkQueryPool.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyQueryPool(self._parent, self, self._alloc)


class Queue(Node, VkQueue):
    def __init__(self, device, queueFamilyIndex, queueIndex):
        raw = _cw.vkGetDeviceQueue(device, queueFamilyIndex, queueIndex)
        VkQueue.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = None

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkQueue.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        pass    # not owned: queues, physical devices, displays, ...


class RenderPass(Node, VkRenderPass):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateRenderPass(device, pCreateInfo, pAllocator)
        VkRenderPass.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkRenderPass.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyRenderPass(self._parent, self, self._alloc)


class Sampler(Node, VkSampler):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateSampler(device, pCreateInfo, pAllocator)
        VkSampler.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkSampler.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroySampler(self._parent, self, self._alloc)


class SamplerYcbcrConversion(Node, VkSamplerYcbcrConversion):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateSamplerYcbcrConversion(device, pCreateInfo, pAllocator)
        VkSamplerYcbcrConversion.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkSamplerYcbcrConversion.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroySamplerYcbcrConversion(self._parent, self, self._alloc)


class Semaphore(Node, VkSemaphore):
    def __init__(self, device, pCreateInfo=None, pAllocator=None):
        if pCreateInfo is None:
            pCreateInfo = VkSemaphoreCreateInfo()
        raw = _cw.vkCreateSemaphore(device, pCreateInfo, pAllocator)
        VkSemaphore.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkSemaphore.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroySemaphore(self._parent, self, self._alloc)


class SemaphoreSciSyncPoolNV(Node, VkSemaphoreSciSyncPoolNV):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateSemaphoreSciSyncPoolNV(device, pCreateInfo, pAllocator)
        VkSemaphoreSciSyncPoolNV.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkSemaphoreSciSyncPoolNV.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroySemaphoreSciSyncPoolNV(self._parent, self, self._alloc)


class ShaderEXT(Node, VkShaderEXT):
    def __init__(self, *a, **k):
        raise TypeError('ShaderEXT has no single create command: use ShaderEXT.adopt(parent, handle)')

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkShaderEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyShaderEXT(self._parent, self, self._alloc)


class ShaderInstrumentationARM(Node, VkShaderInstrumentationARM):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateShaderInstrumentationARM(device, pCreateInfo, pAllocator)
        VkShaderInstrumentationARM.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkShaderInstrumentationARM.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyShaderInstrumentationARM(self._parent, self, self._alloc)


class ShaderModule(Node, VkShaderModule):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateShaderModule(device, pCreateInfo, pAllocator)
        VkShaderModule.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkShaderModule.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyShaderModule(self._parent, self, self._alloc)


class SurfaceKHR(Node, VkSurfaceKHR):
    def __init__(self, *a, **k):
        raise TypeError('SurfaceKHR has no single create command: use SurfaceKHR.adopt(parent, handle)')

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkSurfaceKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroySurfaceKHR(self._parent, self, self._alloc)


class SwapchainKHR(Node, VkSwapchainKHR):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateSwapchainKHR(device, pCreateInfo, pAllocator)
        VkSwapchainKHR.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkSwapchainKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroySwapchainKHR(self._parent, self, self._alloc)


class TensorARM(Node, VkTensorARM):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateTensorARM(device, pCreateInfo, pAllocator)
        VkTensorARM.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkTensorARM.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyTensorARM(self._parent, self, self._alloc)


class TensorViewARM(Node, VkTensorViewARM):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateTensorViewARM(device, pCreateInfo, pAllocator)
        VkTensorViewARM.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkTensorViewARM.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyTensorViewARM(self._parent, self, self._alloc)


class ValidationCacheEXT(Node, VkValidationCacheEXT):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateValidationCacheEXT(device, pCreateInfo, pAllocator)
        VkValidationCacheEXT.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkValidationCacheEXT.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyValidationCacheEXT(self._parent, self, self._alloc)


class VideoSessionKHR(Node, VkVideoSessionKHR):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateVideoSessionKHR(device, pCreateInfo, pAllocator)
        VkVideoSessionKHR.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkVideoSessionKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyVideoSessionKHR(self._parent, self, self._alloc)


class VideoSessionParametersKHR(Node, VkVideoSessionParametersKHR):
    def __init__(self, device, pCreateInfo, pAllocator=None):
        raw = _cw.vkCreateVideoSessionParametersKHR(device, pCreateInfo, pAllocator)
        VkVideoSessionParametersKHR.__init__(self, raw.value)
        self._init_node(device)
        self._alloc = pAllocator

    @classmethod
    def adopt(cls, parent, value, allocator=None):
        self = cls.__new__(cls)
        VkVideoSessionParametersKHR.__init__(self, int(getattr(value, 'value', value)))
        self._init_node(parent)
        self._alloc = allocator
        return self

    def _destroy_self(self):
        _cw.vkDestroyVideoSessionParametersKHR(self._parent, self, self._alloc)


DescriptorUpdateTemplateKHR = DescriptorUpdateTemplate
PrivateDataSlotEXT = PrivateDataSlot
SamplerYcbcrConversionKHR = SamplerYcbcrConversion
__all__ = ['Instance', 'Device', 'AccelerationStructureKHR', 'AccelerationStructureNV', 'Buffer', 'BufferCollectionFUCHSIA', 'BufferView', 'CommandBuffer', 'CommandPool', 'CuFunctionNVX', 'CuModuleNVX', 'CudaFunctionNV', 'CudaModuleNV', 'DataGraphPipelineSessionARM', 'DebugReportCallbackEXT', 'DebugUtilsMessengerEXT', 'DeferredOperationKHR', 'DescriptorPool', 'DescriptorSet', 'DescriptorSetLayout', 'DescriptorUpdateTemplate', 'DeviceMemory', 'DisplayKHR', 'DisplayModeKHR', 'Event', 'ExternalComputeQueueNV', 'Fence', 'Framebuffer', 'GpaSessionAMD', 'Image', 'ImageView', 'IndirectCommandsLayoutEXT', 'IndirectCommandsLayoutNV', 'IndirectExecutionSetEXT', 'MicromapEXT', 'OpticalFlowSessionNV', 'PerformanceConfigurationINTEL', 'PhysicalDevice', 'Pipeline', 'PipelineBinaryKHR', 'PipelineCache', 'PipelineLayout', 'PrivateDataSlot', 'QueryPool', 'Queue', 'RenderPass', 'Sampler', 'SamplerYcbcrConversion', 'Semaphore', 'SemaphoreSciSyncPoolNV', 'ShaderEXT', 'ShaderInstrumentationARM', 'ShaderModule', 'SurfaceKHR', 'SwapchainKHR', 'TensorARM', 'TensorViewARM', 'ValidationCacheEXT', 'VideoSessionKHR', 'VideoSessionParametersKHR', 'DescriptorUpdateTemplateKHR', 'PrivateDataSlotEXT', 'SamplerYcbcrConversionKHR']
