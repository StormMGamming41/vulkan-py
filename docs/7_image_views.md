
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 7. Swapchain Image Views

## Why image views?

A `VkImage` represents image storage, but many Vulkan operations work through an image view. An image view describes how a particular image and its subresources are interpreted when used, for example, as a color attachment or sampled texture.

The swapchain gives us a set of images. We create one 2D color image view for each image and use the view corresponding to the image acquired for a frame.

## Subresource range

The sample renders to a single color mip level and a single array layer, so define the range once:

```python
COLOR_RANGE = vk.VkImageSubresourceRange(
    aspectMask=vk.VkImageAspectFlagBits.VK_IMAGE_ASPECT_COLOR_BIT,
    levelCount=1,
    layerCount=1,
)
```

`aspectMask` selects the color aspect. `levelCount` and `layerCount` specify how many mip levels and array layers the view includes. The zero-initialized base mip and base array layer are both zero.

## Creating the views

```python
def create_image_views(self):
    self.views = [
        vk.ImageView(
            self.device,
            vk.VkImageViewCreateInfo(
                image=image,
                viewType=vk.VkImageViewType.VK_IMAGE_VIEW_TYPE_2D,
                format=self.surface_format.format,
                subresourceRange=COLOR_RANGE,
            ),
        )
        for image in self.images
    ]
```

`vk.ImageView` is an owning wrapper: it creates the Vulkan image view and registers it as a child of the device. The swapchain images themselves remain owned by the swapchain.

When rendering, the acquired swapchain image index is also the index into `self.views`. That is how the command buffer selects the view that corresponds to the image currently available for rendering.

---

[← Previous](6_swapchain.md) · [Next →](8_graphics_pipeline.md)
