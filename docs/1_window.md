
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

# 1. Creating a Window

## Introduction

Before Vulkan can present an image, the application needs a native window and a platform-specific surface associated with it. Vulkan deliberately does not create windows itself. We will use [GLFW](https://www.glfw.org/) for window creation and event handling.

Install it with:

```bash
pip install glfw
```

We ask GLFW not to create an OpenGL context because rendering will be performed by Vulkan.

## Application skeleton

Create `hello_triangle_wrp.py` and begin with this structure:

```python
import os
from ctypes import byref, c_void_p

import glfw
import vulkan_py as vk

UINT64_MAX = 0xFFFFFFFFFFFFFFFF
SHADERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shaders")


class App:
    def __init__(self, name="vulkan_py triangle", res=(800, 600)):
        self.name = name
        self.res = res

    def init_window(self):
        ...

    def init_vulkan(self):
        ...

    def main_loop(self):
        ...

    def run(self):
        ...
```

The `SHADERS` path is relative to the script rather than the current working directory. This means the program can be launched from another directory and still find its shaders, provided the `shaders` folder remains beside the script.

## Creating the window

Add `init_window`:

```python
def init_window(self):
    if not glfw.init():
        raise RuntimeError("glfw.init() failed")

    glfw.window_hint(glfw.CLIENT_API, glfw.NO_API)
    glfw.window_hint(glfw.RESIZABLE, False)

    self.window = glfw.create_window(
        self.res[0], self.res[1], self.name, None, None
    )

    if not self.window:
        glfw.terminate()
        raise RuntimeError("glfw.create_window() failed")
```

`glfw.init()` initializes GLFW. `CLIENT_API = NO_API` tells GLFW not to create an OpenGL or OpenGL ES context. `RESIZABLE` is disabled in this first example to keep swapchain recreation out of the initial tutorial; window resizing and swapchain recreation can be added later.

The final two arguments to `glfw.create_window` are the monitor and a shared window. Passing `None` creates a normal window.

## Event loop and cleanup

For now, the main loop only processes window events:

```python
def main_loop(self):
    while not glfw.window_should_close(self.window):
        glfw.poll_events()
```

`glfw.poll_events()` dispatches pending input and window events. `window_should_close()` becomes true after the user requests that the window close.

We will add Vulkan initialization and resource cleanup in later chapters. For the moment, a minimal `run` method can initialize GLFW, create the window, process events, and always release GLFW resources:

```python
def run(self):
    self.init_window()
    try:
        self.main_loop()
    finally:
        if self.window:
            glfw.destroy_window(self.window)
        glfw.terminate()


if __name__ == "__main__":
    App().run()
```

Run the script. You should see a blank window. There is no Vulkan rendering yet; this chapter only establishes the window that Vulkan will present into.

---

[← Previous](get_started.md) · [Next →](2_instance.md)
