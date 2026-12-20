
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 4. Validation Layers and Debug Messages

## Why validation layers?

Vulkan is intentionally explicit, so many mistakes that higher-level APIs might detect automatically are the application's responsibility. Validation layers inspect Vulkan usage and report many incorrect API calls, invalid object lifetimes, unsupported feature combinations, and synchronization mistakes.

The most commonly used layer during development is `VK_LAYER_KHRONOS_validation`. It is supplied by the Vulkan SDK. Validation layers are development tools; applications should not assume that the layer is installed on an end user's machine.

This chapter adds validation as an optional development feature. The minimal rendering example can run without it, but enabling it while developing is strongly recommended.

## Check that the layer is installed

Before enabling a layer, enumerate the layers available from the Vulkan loader:

```python
available_layers = set(vk.vkEnumerateInstanceLayerProperties())

VALIDATION_LAYER = "VK_LAYER_KHRONOS_validation"
if VALIDATION_LAYER not in available_layers:
    raise RuntimeError(f"Validation layer is not available: {VALIDATION_LAYER}")
```

The loader wrapper already converts the returned layer names to Python strings, so a set comparison is sufficient.

## Enable the layer when creating the instance

Add the layer name to `VkInstanceCreateInfo`:

```python
create_info = vk.VkInstanceCreateInfo(
    pApplicationInfo=app_info,
    ppEnabledExtensionNames=required_extensions + ["VK_EXT_debug_utils"],
    ppEnabledLayerNames=[VALIDATION_LAYER],
)
```

`VK_EXT_debug_utils` is an instance extension. Check that it is available in the same way as the GLFW-required extensions before enabling it. The validation layer and the debug-utils extension serve different purposes: the layer performs checks, while debug utils provides the messenger interface through which the application receives messages.

## Create a debug messenger

Vulkan-Py wraps callback function pointers in the same way it wraps other pointer-bearing structure fields. Define and retain a callback:

```python
@vk.PFN_vkDebugUtilsMessengerCallbackEXT
def debug_callback(severity, message_type, callback_data, user_data):
    message = callback_data.contents.pMessage.decode("utf-8", errors="replace")
    print(f"[Vulkan validation] {message}")
    return 0
```

Keep a reference to the callback for as long as the messenger exists. This prevents Python's garbage collector from releasing the callable while Vulkan may still invoke it.

Build the create-info structure and create the managed wrapper:

```python
self.debug_callback = debug_callback

debug_info = vk.VkDebugUtilsMessengerCreateInfoEXT(
    messageSeverity=(
        vk.VkDebugUtilsMessageSeverityFlagBitsEXT.VK_DEBUG_UTILS_MESSAGE_SEVERITY_WARNING_BIT_EXT
        | vk.VkDebugUtilsMessageSeverityFlagBitsEXT.VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT
    ),
    messageType=(
        vk.VkDebugUtilsMessageTypeFlagBitsEXT.VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT
        | vk.VkDebugUtilsMessageTypeFlagBitsEXT.VK_DEBUG_UTILS_MESSAGE_TYPE_VALIDATION_BIT_EXT
        | vk.VkDebugUtilsMessageTypeFlagBitsEXT.VK_DEBUG_UTILS_MESSAGE_TYPE_PERFORMANCE_BIT_EXT
    ),
    pfnUserCallback=self.debug_callback,
)

self.debug_messenger = vk.DebugUtilsMessengerEXT(self.instance, debug_info)
```

The callback receives the message severity, message type, a pointer to callback data, and user data. Returning zero tells Vulkan that the callback has not requested that the calling layer abort the Vulkan call.

The `DebugUtilsMessengerEXT` wrapper is parented to the instance. It is therefore destroyed automatically when the instance's ownership tree is closed. You can also close it explicitly before closing the instance.

## Validation during instance creation

The debug messenger is created after the instance in this simple approach. Vulkan also supports placing a `VkDebugUtilsMessengerCreateInfoEXT` in the instance-create `pNext` chain so that messages emitted during instance creation and destruction can be captured. That is a useful refinement, but it is not required to understand the main rendering path.

## When to disable validation

Use validation while developing and debugging. It adds CPU overhead and may produce substantial output, so applications commonly disable the validation layer in release builds. Do not treat a clean validation run as proof that a renderer is correct, but do treat validation messages as important diagnostics that should be investigated.

---

[← Previous](2.1_commands.md) · [Next →](4_physical_device.md)
