
<!--
Copyright (C) 2026 Gorank Panwar
SPDX-License-Identifier: GPL-3.0-or-later
-->


# 9. Command Pools and Command Buffers

## Why command buffers?

Most Vulkan work is not executed immediately by calling a drawing function. Instead, commands are recorded into a command buffer and later submitted to a queue. This lets the driver process a batch of work and allows command recording to be performed independently of execution.

A command buffer is allocated from a command pool. The pool belongs to a logical device and is associated with a queue family. A command buffer can only be submitted to a queue from a compatible family.

## Creating a command pool

```python
def create_command_pool(self):
    self.command_pool = vk.CommandPool(
        self.device,
        vk.VkCommandPoolCreateInfo(
            flags=vk.VkCommandPoolCreateFlagBits.VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT,
            queueFamilyIndex=self.graphics_family,
        ),
    )
```

The reset flag allows an individual command buffer to be reset and recorded again. The pool uses the graphics queue family selected earlier.

## Allocating command buffers

```python
def create_command_buffers(self):
    self.command_buffer = vk.CommandBuffer.allocate(
        self.command_pool,
        vk.VkCommandBufferAllocateInfo(
            commandPool=self.command_pool,
            level=vk.VkCommandBufferLevel.VK_COMMAND_BUFFER_LEVEL_PRIMARY,
            commandBufferCount=1,
        ),
    )[0]
```

`CommandBuffer` is pool-managed. It does not have an ordinary constructor that independently creates a command buffer. Instead, `allocate` calls Vulkan's allocation command and adopts the returned handles as children of the command pool. When the pool is closed, its child command buffers are released before the pool is destroyed.

The sample allocates one command buffer for each frame slot. The Frames in Flight chapter explains why the CPU must not reset or record a command buffer while the GPU may still be executing it.

## Recording outline

The sample's `record_command_buffer(image_index)` function performs these operations:

1. Reset and begin the command buffer.
2. Transition the acquired swapchain image to `COLOR_ATTACHMENT_OPTIMAL`.
3. Begin dynamic rendering with the corresponding image view.
4. Bind the graphics pipeline.
5. Set the dynamic viewport and scissor.
6. Issue `vkCmdDraw` for three vertices.
7. End dynamic rendering.
8. Transition the image to `PRESENT_SRC_KHR`.
9. End command-buffer recording.

The next chapter walks through these operations and how they fit into a frame.

---

[← Previous](8_graphics_pipeline.md) · [Next →](10_rendering.md)
