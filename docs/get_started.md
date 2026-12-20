
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# Vulkan-Py Tutorial: Getting Started

## Tutorial roadmap

This first part builds a complete **Hello Triangle** application using Vulkan-Py. It ends when the triangle is rendered and presented, including the synchronization needed to safely process frames.

1. [Window](1_window.md)
2. [Vulkan instance](2_instance.md)
3. [Vulkan commands and the wrapper API](2.1_commands.md)
4. [Validation layers and debug messages](3_validation_layers.md)
5. [Physical device and queue families](4_physical_device.md)
6. [Logical device and queues](5_logical_device.md)
7. [Window surface and swapchain](6_swapchain.md)
8. [Swapchain image views](7_image_views.md)
9. [Graphics pipeline and shaders](8_graphics_pipeline.md)
10. [Command pool and command buffers](9_command_buffers.md)
11. [Rendering and presentation](10_rendering.md)
12. [Frames in flight](11_frames_in_flight.md)

## Introduction

[Vulkan](https://www.vulkan.org/) is a low-level, cross-platform graphics and compute API. It gives an application explicit control over GPU resources, command submission, and synchronization. That control is powerful, but it also means that Vulkan requires more setup than APIs that hide these details.

**Vulkan-Py** provides Python bindings generated from Khronos' `vk.xml`, together with a wrapper layer for Vulkan handles, structures, and commands. The aim of this tutorial is to teach Vulkan itself while using those wrappers to make Python code less cumbersome. The wrappers do not remove Vulkan's rules: image layouts, queue capabilities, synchronization, object lifetime, and feature requirements still matter.

The tutorial follows the progression of the [official Khronos Vulkan Tutorial](https://docs.vulkan.org/tutorial/latest/00_Introduction.html), but the implementation is adapted to the project in this repository. In particular, the example uses **Vulkan 1.3 dynamic rendering and Synchronization 2**. It therefore does not create a traditional render pass or framebuffer.

## Requirements

- **Python**: Python 3.12 is the development version used for this project. Other versions may work if the package dependencies and generated bindings are compatible.
- **Vulkan-capable GPU and driver**: The installed driver must expose Vulkan 1.3 and the features used by the sample, including `dynamicRendering` and `synchronization2`.
- **Vulkan SDK**: Recommended for the validation layers and development utilities. Install it from the [LunarG Vulkan SDK page](https://vulkan.lunarg.com/sdk/home).
- **Vulkan-Py**: Install the package with `pip install vulkan-py`, or install the local project in editable mode while developing it.
- **GLFW**: Install with `pip install glfw`.

The example also expects precompiled SPIR-V shader files in its `shaders` directory. The repository includes both GLSL source files and their `.spv` outputs.

## Verify the environment

Check that Python can import the package:

```bash
python -c "import vulkan_py; print('Vulkan-Py imported successfully')"
```

Then check that the Vulkan loader can see a device:

```bash
vulkaninfo --summary
```

The `vkcube` utility, supplied with the Vulkan SDK on supported platforms, is another useful independent check that the driver and presentation stack work.

## About the example location

The published tutorial example is intended to live in `example/hello_triangle_wrp.py`, with shaders in `example/shaders/`. The copy currently placed under `src/` in this development archive is a temporary testing arrangement and is **not** the intended published location. The sample locates shaders relative to `__file__`, so keep the `shaders` directory beside the script when moving it back to `example/`.

## How to read the code examples

The tutorial uses `import vulkan_py as vk` consistently. This keeps Vulkan names visibly associated with the package and avoids importing hundreds of generated names into the global namespace.

There are three layers to recognize:

1. **Vulkan data types**, such as `VkInstanceCreateInfo` and `VkImageViewCreateInfo`.
2. **Vulkan-Py handle wrappers**, such as `vk.Instance`, `vk.Device`, `vk.SwapchainKHR`, and `vk.ImageView`. These represent Vulkan handles and track parent/child ownership.
3. **Wrapped commands**, such as `vk.vkGetPhysicalDeviceProperties(...)`, which provide Python-friendly argument and output handling for many Vulkan calls.

Some operations still involve an external library. GLFW creates the window and the native Vulkan surface, while Vulkan-Py adopts the resulting surface handle so that its lifetime is associated with the instance.

---

[Next →](1_window.md)
