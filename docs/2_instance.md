
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 2. Creating a Vulkan Instance

## What is an instance?

The `VkInstance` is the connection between an application and the Vulkan implementation provided by the loader and installed drivers. It is the root for instance-level operations, such as enumerating physical devices and creating a platform surface.

An instance is not a GPU and does not represent a logical device. It establishes the application's Vulkan context and enables the instance extensions and layers the application needs.

## Application information

Import Vulkan-Py using the package namespace:

```python
import vulkan_py as vk
```

The wrapper structures accept Python strings and lists for fields that represent strings and arrays. Vulkan-Py handles the corresponding native representation and structure bookkeeping.

Create `create_instance` in `App`:

```python
def create_instance(self):
    app_info = vk.VkApplicationInfo(
        pApplicationName=self.name,
        applicationVersion=(1 << 22),
        pEngineName="No Engine",
        engineVersion=(1 << 22),
        apiVersion=(1 << 22) | (3 << 12),
    )
```

`VkApplicationInfo` supplies descriptive application and engine metadata and the Vulkan API version requested by the application. The version expression above encodes Vulkan 1.3. It does not by itself guarantee that the physical device supports every optional feature introduced by that version; those features must still be queried and enabled when creating the logical device.

## Instance extensions

GLFW tells us which instance extensions are required to create a surface for the current window system. We must enable those extensions when creating the instance.

```python
    required_extensions = glfw.get_required_instance_extensions()
    supported_extensions = vk.vkEnumerateInstanceExtensionProperties()

    for extension in required_extensions:
        if extension not in supported_extensions:
            raise RuntimeError(f"Required extension not supported: {extension}")
```

`vkEnumerateInstanceExtensionProperties()` is a global command: it does not require an instance because the instance has not been created yet. The loader wrapper returns a Python list of extension-name strings. The GLFW list also contains strings, so the sample can compare the names directly.

Now create the instance-create structure and instance:

```python
    create_info = vk.VkInstanceCreateInfo(
        pApplicationInfo=app_info,
        ppEnabledExtensionNames=required_extensions,
    )

    self.raw_instance = vk.vkCreateInstance(create_info, None)
    self.instance = vk.Instance(self.raw_instance)
```

The first call creates the native Vulkan handle. The second wraps that handle in `vk.Instance`, which loads instance-level commands on demand and becomes the parent for instance-owned wrapper objects.

The distinction is intentional: `raw_instance` is the native handle returned by the create command; `instance` is the Vulkan-Py wrapper. In later chapters, commands that use the wrapper can receive it directly, and child objects can register their ownership with it.

## Why is the structure call so short?

In the raw C API, `VkInstanceCreateInfo` contains pointers and explicit counts. In this project, `VkInstanceCreateInfo` is a wrapped structure. Its metadata describes which fields are strings, arrays, nested structures, or pointer references. Assigning a Python list to `ppEnabledExtensionNames` lets the wrapper build the native array and count.

This convenience does not validate every Vulkan semantic requirement. The application remains responsible for enabling the right extensions, choosing supported features, and respecting object lifetime rules.

## Cleanup

`vk.Instance` is a managed wrapper. Its `close()` method destroys its children before destroying the instance itself. For this reason, later-created instance children such as the surface and debug messenger should be parented to this instance.

At application shutdown, once device-owned objects have also been released, close the instance:

```python
self.instance.close()
```

The wrapper's ownership tree is described in [Vulkan commands and the wrapper API](2.1_commands.md). The complete application will use a `try/finally` cleanup path so resources are released even if initialization or the event loop raises an exception.

---

[← Previous](1_window.md) · [Next →](2.1_commands.md)
