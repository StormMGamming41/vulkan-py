
<!--
Copyright (C) 2026 Gorank Panwar
SPDX-License-Identifier: GPL-3.0-or-later
-->


# 10. Rendering and Presentation

## The frame at a glance

A basic Vulkan frame follows this sequence:

1. Wait until the previous use of the frame's resources has finished.
2. Acquire an available image from the swapchain.
3. Record commands that render into that image.
4. Submit the command buffer to a queue.
5. Present the image to the window system.

The CPU calls that start GPU work usually return before that work has completed. Semaphores and fences make the required ordering explicit.

## Image layout transitions

Vulkan images have layouts that describe how they are currently used. Before rendering, the acquired swapchain image must be in `COLOR_ATTACHMENT_OPTIMAL`. Before presentation, it must be in `PRESENT_SRC_KHR`.

The example uses Synchronization 2 through `vkCmdPipelineBarrier2` and `VkImageMemoryBarrier2`. Its helper describes the old and new layouts, source and destination pipeline stages, and source and destination access masks:

```python
def transition(self, image, old, new,
               src_stage, src_access, dst_stage, dst_access):
    vk.vkCmdPipelineBarrier2(
        self.device,
        self.command_buffer,
        vk.VkDependencyInfo(
            pImageMemoryBarriers=[
                vk.VkImageMemoryBarrier2(
                    srcStageMask=src_stage,
                    srcAccessMask=src_access,
                    dstStageMask=dst_stage,
                    dstAccessMask=dst_access,
                    oldLayout=old,
                    newLayout=new,
                    srcQueueFamilyIndex=vk.VK_QUEUE_FAMILY_IGNORED,
                    dstQueueFamilyIndex=vk.VK_QUEUE_FAMILY_IGNORED,
                    image=image,
                    subresourceRange=COLOR_RANGE,
                )
            ],
        ),
    )
```

The queue-family indices are ignored because the same queue family handles rendering and presentation in this example. The source and destination stage/access masks describe the relevant memory dependencies. The first transition starts from `UNDEFINED`, so previous image contents are not preserved.

## Beginning dynamic rendering

After transitioning the image, begin rendering:

```python
vk.vkCmdBeginRendering(
    self.device,
    cmd,
    vk.VkRenderingInfo(
        renderArea=vk.VkRect2D(extent=self.extent),
        layerCount=1,
        pColorAttachments=[
            vk.VkRenderingAttachmentInfo(
                imageView=self.views[image_index],
                imageLayout=vk.VkImageLayout.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
                loadOp=vk.VkAttachmentLoadOp.VK_ATTACHMENT_LOAD_OP_CLEAR,
                storeOp=vk.VkAttachmentStoreOp.VK_ATTACHMENT_STORE_OP_STORE,
                clearValue=vk.VkClearValue(
                    color=vk.VkClearColorValue(
                        float32=(0.02, 0.02, 0.04, 1.0),
                    ),
                ),
            )
        ],
    ),
)
```

The color attachment uses the view for the acquired swapchain image. `loadOp=CLEAR` clears it to the specified dark color before drawing. `storeOp=STORE` preserves the rendered result so it can be presented.

## Drawing the triangle

Bind the graphics pipeline and set the dynamic viewport and scissor:

```python
vk.vkCmdBindPipeline(
    self.device, cmd,
    vk.VkPipelineBindPoint.VK_PIPELINE_BIND_POINT_GRAPHICS,
    self.pipeline,
)

vk.vkCmdSetViewport(
    self.device, cmd, 0,
    [vk.VkViewport(
        width=float(self.extent.width),
        height=float(self.extent.height),
        minDepth=0.0,
        maxDepth=1.0,
    )],
)

vk.vkCmdSetScissor(
    self.device, cmd, 0,
    [vk.VkRect2D(extent=self.extent)],
)

vk.vkCmdDraw(self.device, cmd, 3, 1, 0, 0)
vk.vkCmdEndRendering(self.device, cmd)
```

The draw call has three vertices, one instance, a first vertex of zero, and a first instance of zero. The vertex shader uses `gl_VertexIndex` to generate the triangle's positions, so no vertex buffer is bound.

After rendering, transition the image from `COLOR_ATTACHMENT_OPTIMAL` to `PRESENT_SRC_KHR`, then call `vk.vkEndCommandBuffer(...)` to finish recording.

## Acquire, submit, and present

The sample acquires an image using `vk.vkAcquireNextImageKHR`. The image-available semaphore is signaled when the presentation engine has made that image available. Queue submission waits on that semaphore before executing the rendering commands.

The submission signals a render-finished semaphore. Presentation waits on that semaphore, ensuring the image is not presented before rendering has completed.

The exact `VkSubmitInfo2` and `VkPresentInfoKHR` construction is shown in `draw_frame` in the reference example. The next chapter examines the synchronization objects and their indexing in more detail.

---

[← Previous](9_command_buffers.md) · [Next →](11_frames_in_flight.md)
