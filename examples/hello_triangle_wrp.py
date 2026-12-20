
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later

import os
from ctypes import byref, c_void_p

import glfw
import vulkan_py as vk


UINT64_MAX = 0xFFFFFFFFFFFFFFFF
MAX_FRAMES_IN_FLIGHT = 2
SHADERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shaders")

STAGE = vk.VkPipelineStageFlagBits2
ACCESS = vk.VkAccessFlagBits2
LAYOUT = vk.VkImageLayout

COLOR_RANGE = vk.VkImageSubresourceRange(
    aspectMask=vk.VkImageAspectFlagBits.VK_IMAGE_ASPECT_COLOR_BIT,
    levelCount=1,
    layerCount=1,
)


class App:

    def __init__(self, name="vulkan_py triangle", res=(800, 600)):
        self.name = name
        self.res = res

    # ---------------------------------------------------------
    # Window
    # ---------------------------------------------------------

    def init_window(self):
        if not glfw.init():
            raise RuntimeError("glfw.init() failed")

        glfw.window_hint(glfw.CLIENT_API, glfw.NO_API)
        glfw.window_hint(glfw.RESIZABLE, False)

        self.window = glfw.create_window(
            self.res[0],
            self.res[1],
            self.name,
            None,
            None,
        )

        if not self.window:
            glfw.terminate()
            raise RuntimeError("glfw.create_window() failed")

    # ---------------------------------------------------------
    # Instance and surface
    # ---------------------------------------------------------

    def create_instance(self):
        app_info = vk.VkApplicationInfo(
            pApplicationName=self.name,
            applicationVersion=(1<<22),
            pEngineName="No Engine",
            engineVersion=(1<<22),
            apiVersion=(1 << 22) | (3 << 12),
        )

        req_exts = glfw.get_required_instance_extensions()
        sup_exts = vk.vkEnumerateInstanceExtensionProperties()

        for ext in req_exts:
            if ext not in sup_exts:
                raise RuntimeError("Unsupported extensions requirest") 

        create_info = vk.VkInstanceCreateInfo(
            pApplicationInfo=app_info,
            ppEnabledExtensionNames=req_exts,
        )

        self.raw_instance = vk.vkCreateInstance(create_info, None)
        self.instance = vk.Instance(self.raw_instance)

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

    # ---------------------------------------------------------
    # Physical device and logical device
    # ---------------------------------------------------------

    def pick_physical_device(self):
        required_extensions = {"VK_KHR_swapchain"}
        api_1_3 = (1 << 22) | (3 << 12)

        for physical_device in vk.PhysicalDevice.enumerate(self.instance):
            properties = vk.vkGetPhysicalDeviceProperties(
                self.instance,
                physical_device,
            )
            if properties.apiVersion < api_1_3:
                continue

            available_extensions = {
                extension.extensionName.decode("utf-8").rstrip("\x00")
                for extension in vk.vkEnumerateDeviceExtensionProperties(
                    self.instance,
                    physical_device,
                    None,
                )
            }
            if not required_extensions.issubset(available_extensions):
                continue

            # Vulkan 1.3 features are queried through the features2 pNext chain.
            features13 = vk.VkPhysicalDeviceVulkan13Features()
            features2 = vk.VkPhysicalDeviceFeatures2(pNext=features13)
            self.instance.vkGetPhysicalDeviceFeatures2(
                physical_device,
                features2,
            )
            if not (features13.dynamicRendering and features13.synchronization2):
                continue

            families = vk.vkGetPhysicalDeviceQueueFamilyProperties(
                self.instance,
                physical_device,
            )

            for i, family in enumerate(families):
                graphics = bool(
                    family.queueFlags
                    & vk.VkQueueFlagBits.VK_QUEUE_GRAPHICS_BIT
                )
                present = vk.vkGetPhysicalDeviceSurfaceSupportKHR(
                    self.instance,
                    physical_device,
                    i,
                    self.surface,
                )

                if graphics and present:
                    self.physical_device = physical_device
                    self.graphics_family = i
                    break

            if hasattr(self, "physical_device"):
                break

        if not hasattr(self, "physical_device"):
            raise RuntimeError(
                "No suitable Vulkan 1.3 device found with swapchain, "
                "dynamic rendering, synchronization2, and a graphics/present queue"
            )

    def create_logical_device(self):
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

        raw_device = vk.vkCreateDevice(
            self.instance,
            self.physical_device,
            create_info,
            None,
        )

        self.device = vk.Device(raw_device, self.instance)
        self.queue = vk.Queue(self.device, self.graphics_family, 0)

    # ---------------------------------------------------------
    # Swapchain and image views
    # ---------------------------------------------------------

    def create_swapchain(self):
        caps = vk.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(
            self.instance,
            self.physical_device,
            self.surface,
        )

        surface_formats = vk.vkGetPhysicalDeviceSurfaceFormatsKHR(
            self.instance,
            self.physical_device,
            self.surface,
        )

        self.surface_format = surface_formats[0]
        self.extent = caps.currentExtent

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
        self.images = vk.vkGetSwapchainImagesKHR(
            self.device,
            self.swapchain,
        )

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

    # ---------------------------------------------------------
    # Graphics pipeline
    # ---------------------------------------------------------

    def load_shader(self, name):
        path = os.path.join(SHADERS, name)

        with open(path, "rb") as f:
            code = f.read()

        return vk.ShaderModule(
            self.device,
            vk.VkShaderModuleCreateInfo(pCode=code),
        )

    def create_graphics_pipeline(self):
        self.vert = self.load_shader("triangle.vert.spv")
        self.frag = self.load_shader("triangle.frag.spv")

        self.pipeline_layout = vk.PipelineLayout(
            self.device,
            vk.VkPipelineLayoutCreateInfo(),
        )

        pipeline_info = vk.VkGraphicsPipelineCreateInfo(
            pNext=vk.VkPipelineRenderingCreateInfo(
                pColorAttachmentFormats=[self.surface_format.format],
            ),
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
            pVertexInputState=vk.VkPipelineVertexInputStateCreateInfo(),
            pInputAssemblyState=vk.VkPipelineInputAssemblyStateCreateInfo(
                topology=vk.VkPrimitiveTopology.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST,
            ),
            pViewportState=vk.VkPipelineViewportStateCreateInfo(
                viewportCount=1,
                scissorCount=1,
            ),
            pRasterizationState=vk.VkPipelineRasterizationStateCreateInfo(
                lineWidth=1.0,
            ),
            pMultisampleState=vk.VkPipelineMultisampleStateCreateInfo(
                rasterizationSamples=vk.VkSampleCountFlagBits.VK_SAMPLE_COUNT_1_BIT,
            ),
            pColorBlendState=vk.VkPipelineColorBlendStateCreateInfo(
                pAttachments=[
                    vk.VkPipelineColorBlendAttachmentState(
                        colorWriteMask=0xF,
                    )
                ],
            ),
            pDynamicState=vk.VkPipelineDynamicStateCreateInfo(
                pDynamicStates=[
                    vk.VkDynamicState.VK_DYNAMIC_STATE_VIEWPORT,
                    vk.VkDynamicState.VK_DYNAMIC_STATE_SCISSOR,
                ],
            ),
            layout=self.pipeline_layout,
        )

        raw_pipeline = vk.vkCreateGraphicsPipelines(
            self.device,
            vk.VkPipelineCache(0),
            [pipeline_info],
            None,
        )[0]

        self.pipeline = vk.Pipeline.adopt(
            self.device,
            raw_pipeline,
        )

    # ---------------------------------------------------------
    # Command pool and command buffer
    # ---------------------------------------------------------

    def create_command_pool(self):
        self.command_pool = vk.CommandPool(
            self.device,
            vk.VkCommandPoolCreateInfo(
                flags=vk.VkCommandPoolCreateFlagBits.VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT,
                queueFamilyIndex=self.graphics_family,
            ),
        )

    def create_command_buffers(self):
        self.command_buffers = vk.CommandBuffer.allocate(
            self.command_pool,
            vk.VkCommandBufferAllocateInfo(
                commandPool=self.command_pool,
                level=vk.VkCommandBufferLevel.VK_COMMAND_BUFFER_LEVEL_PRIMARY,
                commandBufferCount=MAX_FRAMES_IN_FLIGHT,
            ),
        )

    # ---------------------------------------------------------
    # Synchronization
    # ---------------------------------------------------------

    def create_sync_objects(self):
        self.image_available = [
            vk.Semaphore(self.device)
            for _ in range(MAX_FRAMES_IN_FLIGHT)
        ]

        # Presentation is associated with swapchain image indices, not frame slots.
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

        # Tracks which frame fence currently protects each swapchain image.
        self.images_in_flight = [None for _ in self.images]
        self.current_frame = 0

    # ---------------------------------------------------------
    # Recording helpers
    # ---------------------------------------------------------

    def transition(
        self,
        cmd,
        image,
        old,
        new,
        src_stage,
        src_access,
        dst_stage,
        dst_access,
    ):
        vk.vkCmdPipelineBarrier2(
            self.device,
            cmd,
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

    def record_command_buffer(self, cmd, image_index):

        vk.vkResetCommandBuffer(self.device, cmd, 0)

        vk.vkBeginCommandBuffer(
            self.device,
            cmd,
            vk.VkCommandBufferBeginInfo(
                flags=vk.VkCommandBufferUsageFlagBits.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT,
            ),
        )

        color_output = STAGE.VK_PIPELINE_STAGE_2_COLOR_ATTACHMENT_OUTPUT_BIT
        color_write = ACCESS.VK_ACCESS_2_COLOR_ATTACHMENT_WRITE_BIT

        self.transition(
            cmd,
            self.images[image_index],
            LAYOUT.VK_IMAGE_LAYOUT_UNDEFINED,
            LAYOUT.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
            color_output,
            0,
            color_output,
            color_write,
        )

        vk.vkCmdBeginRendering(
            self.device,
            cmd,
            vk.VkRenderingInfo(
                renderArea=vk.VkRect2D(extent=self.extent),
                layerCount=1,
                pColorAttachments=[
                    vk.VkRenderingAttachmentInfo(
                        imageView=self.views[image_index],
                        imageLayout=LAYOUT.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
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

        vk.vkCmdBindPipeline(
            self.device,
            cmd,
            vk.VkPipelineBindPoint.VK_PIPELINE_BIND_POINT_GRAPHICS,
            self.pipeline,
        )

        vk.vkCmdSetViewport(
            self.device,
            cmd,
            0,
            [
                vk.VkViewport(
                    width=float(self.extent.width),
                    height=float(self.extent.height),
                    minDepth=0.0,
                    maxDepth=1.0,
                )
            ],
        )

        vk.vkCmdSetScissor(
            self.device,
            cmd,
            0,
            [vk.VkRect2D(extent=self.extent)],
        )

        vk.vkCmdDraw(self.device, cmd, 3, 1, 0, 0)
        vk.vkCmdEndRendering(self.device, cmd)

        self.transition(
            cmd,
            self.images[image_index],
            LAYOUT.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
            LAYOUT.VK_IMAGE_LAYOUT_PRESENT_SRC_KHR,
            color_output,
            color_write,
            STAGE.VK_PIPELINE_STAGE_2_BOTTOM_OF_PIPE_BIT,
            0,
        )

        vk.vkEndCommandBuffer(self.device, cmd)

    # ---------------------------------------------------------
    # Rendering
    # ---------------------------------------------------------

    def draw_frame(self):
        frame = self.current_frame
        frame_fence = self.in_flight[frame]

        # Do not reuse this frame slot until its previous GPU work has finished.
        vk.vkWaitForFences(
            self.device,
            [frame_fence],
            1,
            UINT64_MAX,
        )

        image_index, _ = vk.vkAcquireNextImageKHR(
            self.device,
            self.swapchain,
            UINT64_MAX,
            self.image_available[frame],
            vk.VkFence(0),
        )

        # A swapchain image may still be in use by a different frame slot.
        previous_fence = self.images_in_flight[image_index]
        if previous_fence is not None:
            vk.vkWaitForFences(
                self.device,
                [previous_fence],
                1,
                UINT64_MAX,
            )

        self.images_in_flight[image_index] = frame_fence
        vk.vkResetFences(self.device, [frame_fence])

        cmd = self.command_buffers[frame]
        self.record_command_buffer(cmd, image_index)

        color_output = STAGE.VK_PIPELINE_STAGE_2_COLOR_ATTACHMENT_OUTPUT_BIT

        vk.vkQueueSubmit2(
            self.device,
            self.queue,
            [
                vk.VkSubmitInfo2(
                    pWaitSemaphoreInfos=[
                        vk.VkSemaphoreSubmitInfo(
                            semaphore=self.image_available[frame],
                            stageMask=color_output,
                        )
                    ],
                    pCommandBufferInfos=[
                        vk.VkCommandBufferSubmitInfo(
                            commandBuffer=cmd,
                        )
                    ],
                    pSignalSemaphoreInfos=[
                        vk.VkSemaphoreSubmitInfo(
                            semaphore=self.render_finished[image_index],
                            stageMask=STAGE.VK_PIPELINE_STAGE_2_ALL_COMMANDS_BIT,
                        )
                    ],
                )
            ],
            frame_fence,
        )

        vk.vkQueuePresentKHR(
            self.device,
            self.queue,
            vk.VkPresentInfoKHR(
                pWaitSemaphores=[self.render_finished[image_index]],
                pSwapchains=[self.swapchain],
                pImageIndices=[image_index],
            ),
        )

        self.current_frame = (frame + 1) % MAX_FRAMES_IN_FLIGHT

    def main_loop(self):
        while not glfw.window_should_close(self.window):
            glfw.poll_events()
            self.draw_frame()

    # ---------------------------------------------------------
    # Application lifecycle
    # ---------------------------------------------------------

    def init_vulkan(self):
        self.create_instance()
        self.create_surface()
        self.pick_physical_device()
        self.create_logical_device()
        self.create_swapchain()
        self.create_image_views()
        self.create_graphics_pipeline()
        self.create_command_pool()
        self.create_command_buffers()
        self.create_sync_objects()

    def run(self):
        self.init_window()

        try:
            self.init_vulkan()
            self.main_loop()
        finally:
            if hasattr(self, "instance"):
                if hasattr(self, "device"):
                    vk.vkDeviceWaitIdle(self.device)
                self.instance.close()

            if self.window:
                glfw.destroy_window(self.window)
            glfw.terminate()


if __name__ == "__main__":
    App().run()
