
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 6. Window Surface and Swapchain

## The window surface

A Vulkan surface represents the platform window that images will be presented to. Vulkan does not create the native window; GLFW does that. GLFW also provides the platform integration needed to create a Vulkan surface.

The GLFW function writes the resulting native handle into a pointer supplied by the caller. This is one of the few places in the sample where `ctypes` is needed directly:

```python
from ctypes import byref, c_void_p


def create_surface(self):
    surface_handle = c_void_p(0)

    result = glfw.create_window_surface(
        self.raw_instance.value,
        self.window,
        None,
        byref(surface_handle),
    )

    if result != 0:
        raise RuntimeError(f"glfwCreateWindowSurface failed: {result}")

    self.surface = vk.SurfaceKHR.adopt(
        self.instance,
        surface_handle.value,
    )
```

`SurfaceKHR` has no ordinary Vulkan create-info constructor because the native surface is created by GLFW. `adopt` wraps the returned handle and registers it as an instance child. This is a good example of how Vulkan-Py supports interoperation with other libraries without giving up managed handle ownership.

## What is a swapchain?

Vulkan does not provide an implicit default framebuffer. To display rendered images, the application creates a **swapchain**: a collection of images that can be acquired, rendered into, and presented to the window system.

The swapchain is created for a particular surface. Its parameters include the image format, extent, usage, presentation mode, and image count. These must be compatible with the surface capabilities reported by the physical device.

## Querying surface capabilities and formats

```python
caps = vk.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(
    self.instance, self.physical_device, self.surface
)

surface_formats = vk.vkGetPhysicalDeviceSurfaceFormatsKHR(
    self.instance, self.physical_device, self.surface
)

self.surface_format = surface_formats[0]
self.extent = caps.currentExtent
```

Surface capabilities describe limits such as the supported image count, current extent, allowed image usage, and supported transforms. Surface formats describe the color formats and color spaces available for presentation.

The example chooses the first reported surface format and uses `currentExtent`. This is intentionally a minimal choice for a fixed-size tutorial window. A production application should select a format deliberately, handle a variable extent when the surface reports one, and clamp the requested image count to the supported minimum and maximum.

## Creating the swapchain

```python
create_info = vk.VkSwapchainCreateInfoKHR(
    surface=self.surface,
    minImageCount=caps.minImageCount,
    imageFormat=self.surface_format.format,
    imageColorSpace=self.surface_format.colorSpace,
    imageExtent=self.extent,
    imageArrayLayers=1,
    imageUsage=vk.VkImageUsageFlagBits.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT,
    imageSharingMode=vk.VkSharingMode.VK_SHARING_MODE_EXCLUSIVE,
    preTransform=caps.currentTransform,
    compositeAlpha=vk.VkCompositeAlphaFlagBitsKHR.VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR,
    presentMode=vk.VkPresentModeKHR.VK_PRESENT_MODE_FIFO_KHR,
    clipped=1,
)

self.swapchain = vk.SwapchainKHR(self.device, create_info)
self.images = vk.vkGetSwapchainImagesKHR(self.device, self.swapchain)
```

A few important choices:

- `imageUsage` requests color-attachment usage because the images are rendered into.
- `EXCLUSIVE` sharing is appropriate because the sample uses one queue family for graphics and presentation.
- `FIFO` is the guaranteed presentation mode and synchronizes presentation with the display refresh cycle.
- `clipped=1` allows pixels obscured by other windows to be discarded.

`vk.SwapchainKHR` creates and owns the swapchain. The images returned by `vkGetSwapchainImagesKHR` are owned by the swapchain; do not destroy them individually. We will create image views for them in the next chapter.

---

[← Previous](5_logical_device.md) · [Next →](7_image_views.md)
