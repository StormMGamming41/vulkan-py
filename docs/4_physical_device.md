
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 4. Selecting a Physical Device

## Physical devices

A physical device represents a Vulkan-capable GPU exposed by the system. An application usually enumerates the available devices, inspects their capabilities, and chooses one that can perform the work it needs.

The Hello Triangle implementation checks each enumerated device for the requirements of this sample: Vulkan 1.3, the swapchain extension, the `dynamicRendering` and `synchronization2` features, and a queue family that supports both graphics commands and presentation. The first device that satisfies all of these requirements is selected. A production renderer may apply additional preferences, such as discrete-GPU preference, memory budget, and supported presentation modes.

## Enumerating devices and checking suitability

Add `pick_physical_device` to `App`. The implementation checks each device for the requirements of this example before selecting it:

```python
def pick_physical_device(self):
    required_extensions = {"VK_KHR_swapchain"}
    api_1_3 = (1 << 22) | (3 << 12)

    for physical_device in vk.PhysicalDevice.enumerate(self.instance):
        properties = vk.vkGetPhysicalDeviceProperties(
            self.instance, physical_device
        )
        if properties.apiVersion < api_1_3:
            continue

        available_extensions = {
            ext.extensionName.decode("utf-8").rstrip("\x00")
            for ext in vk.vkEnumerateDeviceExtensionProperties(
                self.instance, physical_device, None
            )
        }
        if not required_extensions.issubset(available_extensions):
            continue

        features13 = vk.VkPhysicalDeviceVulkan13Features()
        features2 = vk.VkPhysicalDeviceFeatures2(pNext=features13)
        self.instance.vkGetPhysicalDeviceFeatures2(
            physical_device, features2
        )
        if not (features13.dynamicRendering and features13.synchronization2):
            continue

        families = vk.vkGetPhysicalDeviceQueueFamilyProperties(
            self.instance, physical_device
        )
        for i, family in enumerate(families):
            graphics = bool(
                family.queueFlags
                & vk.VkQueueFlagBits.VK_QUEUE_GRAPHICS_BIT
            )
            present = vk.vkGetPhysicalDeviceSurfaceSupportKHR(
                self.instance, physical_device, i, self.surface
            )
            if graphics and present:
                self.physical_device = physical_device
                self.graphics_family = i
                break

        if hasattr(self, "physical_device"):
            break

    if not hasattr(self, "physical_device"):
        raise RuntimeError("No suitable Vulkan 1.3 physical device found")
```

`PhysicalDevice.enumerate(instance)` calls the enumeration command and adopts each returned handle as a `vk.PhysicalDevice` wrapper. A physical device is not created by the application, so its wrapper is non-owning; closing the wrapper does not destroy the GPU.

---

[← Previous](2.1_commands.md) · [Next →](5_logical_device.md)
