
<!--
Copyright (C) 2026 Gorank Panwar
SPDX-License-Identifier: GPL-3.0-or-later
-->


# 5. Creating a Logical Device and Queue

## Physical device versus logical device

The physical device describes a GPU and its supported capabilities. A **logical device** (`VkDevice`) is the application's connection to that GPU. It is created after selecting a physical device and specifying the queues, extensions, and optional features the application wants to use.

Device-level commands and most resources are associated with the logical device. The logical device is therefore the parent of objects such as swapchains, image views, pipelines, command pools, semaphores, and fences.

## Queue creation information

Vulkan requires the application to request at least one queue from a queue family. The queue priority is a floating-point value in the range from 0.0 to 1.0.

Our sample uses the graphics-and-present queue family selected in the previous chapter:

```python
create_info = vk.VkDeviceCreateInfo(
    pNext=vk.VkPhysicalDeviceVulkan13Features(
        dynamicRendering=1,
        synchronization2=1,
    ),
    pQueueCreateInfos=[
        vk.VkDeviceQueueCreateInfo(
            queueFamilyIndex=self.graphics_family,
            pQueuePriorities=[1.0],
        )
    ],
    ppEnabledExtensionNames=["VK_KHR_swapchain"],
)
```

The `pNext` chain supplies Vulkan 1.3 feature enables. `dynamicRendering` enables dynamic rendering, which lets us specify attachments while recording commands instead of creating render-pass and framebuffer objects. `synchronization2` enables the newer synchronization commands and structures used by the sample.

The swapchain is provided by the `VK_KHR_swapchain` device extension. Vulkan 1.3 does not make this extension unnecessary; presentation remains an extension-based interaction with the window system.

The sample requests one queue at index zero from the selected family. The wrapper structure accepts the queue priority as a Python list and fills the associated count.

## Creating the device

```python
raw_device = vk.vkCreateDevice(
    self.instance,
    self.physical_device,
    create_info,
    None,
)

self.device = vk.Device(raw_device, self.instance)
self.queue = vk.Queue(self.device, self.graphics_family, 0)
```

The wrapped `vkCreateDevice` command returns a native `VkDevice` handle. We then construct `vk.Device`, passing the instance as its parent. The device wrapper loads device-level commands and manages its child objects.

`vk.Queue` retrieves queue zero from the requested family and wraps it. A queue is retrieved from a device; it is not independently created or destroyed by the application. Its wrapper is non-owning and is parented to the device for consistent lifetime tracking.

## Device lifetime

The device must outlive all objects created from it. Vulkan-Py's parent/child tracking helps enforce the destruction order: closing the device closes its children first, then waits for the device to become idle and destroys it.

In the final application, cleanup begins by waiting for submitted work to finish (the `Device.close()` implementation also waits idle), then closes the instance. Because the surface belongs to the instance while the swapchain and rendering resources belong to the device, keep those relationships in mind when reviewing the cleanup tree.

---

[← Previous](4_physical_device.md) · [Next →](6_swapchain.md)
