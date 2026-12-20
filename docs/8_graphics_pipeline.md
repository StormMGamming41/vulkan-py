
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 8. Shaders and the Graphics Pipeline

## What is a graphics pipeline?

A graphics pipeline describes the operations and fixed-function state used to turn draw commands into rendered primitives. It includes programmable shader stages as well as state for vertex input, primitive assembly, rasterization, multisampling, color blending, and the pipeline layout.

Our first triangle is intentionally simple: the vertex shader generates three positions from `gl_VertexIndex`, so no vertex buffer is needed yet. The fragment shader supplies the triangle's color. The GLSL sources and compiled SPIR-V files are in the example's `shaders/` directory.

## Loading shader modules

Vulkan consumes SPIR-V bytecode, not GLSL source text. The sample loads the precompiled `.spv` files:

```python
def load_shader(self, name):
    path = os.path.join(SHADERS, name)
    with open(path, "rb") as f:
        code = f.read()

    return vk.ShaderModule(
        self.device,
        vk.VkShaderModuleCreateInfo(pCode=code),
    )
```

`VkShaderModuleCreateInfo.pCode` is a pointer to 32-bit SPIR-V words in the Vulkan C API. Vulkan-Py's wrapped structure accepts the bytecode and prepares the native representation. The file must contain valid SPIR-V for the corresponding shader stage.

## Pipeline layout

A pipeline layout describes the descriptor-set layouts and push-constant ranges that shaders may use. Our shaders use neither, so the layout is empty:

```python
self.pipeline_layout = vk.PipelineLayout(
    self.device,
    vk.VkPipelineLayoutCreateInfo(),
)
```

Even a simple graphics pipeline needs a pipeline layout.

## Dynamic rendering

Traditional Vulkan graphics pipelines are associated with a render pass. This sample instead uses **dynamic rendering**, a Vulkan 1.3 feature. It supplies the color attachment format through `VkPipelineRenderingCreateInfo` in the pipeline's `pNext` chain:

```python
pNext=vk.VkPipelineRenderingCreateInfo(
    pColorAttachmentFormats=[self.surface_format.format],
)
```

The same format must be used by the color attachment when command recording begins rendering. Dynamic rendering removes the need to create `VkRenderPass` and `VkFramebuffer` objects for this example; it does not remove the need to transition images to the correct layouts or synchronize their use.

## Pipeline stages and fixed-function state

The sample creates two shader stages:

```python
pStages=[
    vk.VkPipelineShaderStageCreateInfo(
        stage=vk.VkShaderStageFlagBits.VK_SHADER_STAGE_VERTEX_BIT,
        module=self.vert,
        pName="main",
    ),
    vk.VkPipelineShaderStageCreateInfo(
        stage=vk.VkShaderStageFlagBits.VK_SHADER_STAGE_FRAGMENT_BIT,
        module=self.frag,
        pName="main",
    ),
],
```

The remaining state is configured in `create_graphics_pipeline` in the reference example:

- empty vertex-input state, because vertices are generated in the vertex shader;
- triangle-list input assembly;
- viewport and scissor counts set to one;
- fill rasterization with line width 1.0;
- one-sample multisampling;
- color blending disabled, with all color components writable;
- viewport and scissor declared dynamic, so their actual values are set while recording the command buffer;
- the empty pipeline layout created above.

The complete `VkGraphicsPipelineCreateInfo` is then passed to `vk.vkCreateGraphicsPipelines`. That command returns native pipeline handles. The sample adopts the first one:

```python
raw_pipeline = vk.vkCreateGraphicsPipelines(
    self.device,
    vk.VkPipelineCache(0),
    [pipeline_info],
    None,
)[0]

self.pipeline = vk.Pipeline.adopt(self.device, raw_pipeline)
```

This illustrates a wrapper pattern: when a Vulkan command returns a handle rather than creating it through a wrapper constructor, use the wrapper's `adopt` method. The pipeline then participates in device-owned cleanup.

The shader modules are no longer needed after pipeline creation and can be closed when convenient. In this tutorial they remain children of the device and are cleaned up automatically when the device closes.

---

[← Previous](7_image_views.md) · [Next →](9_command_buffers.md)
