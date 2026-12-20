
<!--
Copyright (C) 2026 Gorank Panwar
SPDX-License-Identifier: GPL-3.0-or-later
-->


# 11. Frames in Flight

## Why synchronization is necessary

Vulkan work is asynchronous. A call to submit a command buffer does not mean the GPU has finished executing it. The CPU may continue running while the GPU is still processing the submitted commands.

If the CPU resets a command buffer, reuses a fence, or modifies a resource while the GPU is still using it, the application can create a race. Vulkan requires the application to synchronize these operations explicitly.

A simple renderer can wait for every submitted frame before starting another one. That is easy to understand, but it can leave the CPU idle while the GPU works. We will use two **frames in flight**, allowing the CPU to prepare a later frame while the GPU processes an earlier one.

## Semaphores and fences

The sample uses three synchronization roles:

- **Image-available semaphore**: signaled when the acquired swapchain image is ready for rendering. Queue submission waits on it.
- **Render-finished semaphore**: signaled when rendering has completed. Presentation waits on it before displaying the image.
- **Fence**: lets the CPU know when a submitted frame has completed. The CPU waits for the fence before reusing the resources protected by it.

The sample uses two frame slots:

```python
MAX_FRAMES_IN_FLIGHT = 2
```

Create the objects with Vulkan-Py wrappers:

```python
def create_sync_objects(self):
    self.image_available = [
        vk.Semaphore(self.device)
        for _ in range(MAX_FRAMES_IN_FLIGHT)
    ]

    self.render_finished = [
        vk.Semaphore(self.device)
        for _ in self.images
    ]

    self.in_flight = [
        vk.Fence(
            self.device,
            vk.VkFenceCreateInfo(
                flags=vk.VkFenceCreateFlagBits.VK_FENCE_CREATE_SIGNALED_BIT,
            ),
        )
        for _ in range(MAX_FRAMES_IN_FLIGHT)
    ]

    self.images_in_flight = [None for _ in self.images]
    self.current_frame = 0
```

The image-available semaphores and fences are created per frame slot because they are indexed by `current_frame`. The render-finished semaphore is created per swapchain image because it is indexed by the acquired `image_index`.

Every fence starts signaled. This matters because the first call to `draw_frame` waits for the current frame's fence before submitting any work. If it started unsignaled, the first wait would never complete. `images_in_flight` tracks which fence currently protects each swapchain image; its entries begin as `None` because no image has been submitted yet.

The command pool must also allocate one command buffer for each frame slot:

```python
self.command_buffers = vk.CommandBuffer.allocate(
    self.command_pool,
    vk.VkCommandBufferAllocateInfo(
        commandPool=self.command_pool,
        level=vk.VkCommandBufferLevel.VK_COMMAND_BUFFER_LEVEL_PRIMARY,
        commandBufferCount=MAX_FRAMES_IN_FLIGHT,
    ),
)
```

## The frame loop

The sample's `draw_frame` follows this order:

```python
frame = self.current_frame
frame_fence = self.in_flight[frame]

vk.vkWaitForFences(self.device, [frame_fence], 1, UINT64_MAX)

image_index, _ = vk.vkAcquireNextImageKHR(
    self.device,
    self.swapchain,
    UINT64_MAX,
    self.image_available[frame],
    vk.VkFence(0),
)

previous_fence = self.images_in_flight[image_index]
if previous_fence is not None:
    vk.vkWaitForFences(self.device, [previous_fence], 1, UINT64_MAX)

self.images_in_flight[image_index] = frame_fence
vk.vkResetFences(self.device, [frame_fence])

cmd = self.command_buffers[frame]
self.record_command_buffer(cmd, image_index)
```

The first wait ensures that the CPU does not reuse the current frame slot's command buffer or synchronization objects while its previous submission is still running. After acquiring an image, the `images_in_flight` table checks whether that particular swapchain image is still associated with an earlier frame's fence. This second check matters because the presentation engine can return swapchain images in an order that does not match the CPU's frame index.

The command buffer is submitted with `vk.vkQueueSubmit2`. Its wait semaphore is `image_available[frame]`, its command buffer is `command_buffers[frame]`, and its signal semaphore is `render_finished[image_index]`. The submission's fence is `in_flight[frame]`. Presentation waits on `render_finished[image_index]` and presents the acquired image.

At the end of the frame, advance the frame slot:

```python
self.current_frame = (frame + 1) % MAX_FRAMES_IN_FLIGHT
```

The modulo keeps the index in the range `[0, MAX_FRAMES_IN_FLIGHT)`, cycling between the frame slots.

## Why render-finished semaphores are indexed by image

It may seem that every synchronization object should be indexed by the current frame. That is not true for the render-finished semaphore. It is signaled by the graphics submission for a particular swapchain image, and the presentation operation waits on the semaphore associated with that same image. Presentation is keyed by `image_index`, not by the CPU's `current_frame` slot.

For this reason, `render_finished` has one semaphore per swapchain image. The image-available semaphores and fences, on the other hand, are tied to the frame slots and have `MAX_FRAMES_IN_FLIGHT` entries.

## Cleanup and lifetime

All semaphores, fences, command buffers, image views, pipelines, and the swapchain are children of their owning device or command pool. The wrapper ownership tree destroys children before parents. The application must first ensure submitted work has completed, then close the instance (which closes the device and its children). The sample does this explicitly with `vk.vkDeviceWaitIdle(self.device)` before calling `self.instance.close()`.

## Result

At this point, the application has all the pieces needed to acquire swapchain images, record a draw, submit it with explicit synchronization, and present it. Running the example should display the triangle generated by the vertex and fragment shaders.

The next stage of the tutorial can build on this foundation with swapchain recreation for resizable windows, vertex buffers, descriptors, textures, and more advanced rendering features.

---

[← Previous](10_rendering.md) · [Back to tutorial index](get_started.md)
