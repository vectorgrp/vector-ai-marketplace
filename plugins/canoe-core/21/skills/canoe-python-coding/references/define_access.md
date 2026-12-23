## Global Defines

Global defines can be set in the CANoe Project configuration. These are generated as constants in the `defines` module and can simply be accessed by their name:

```python
import defines
print(defines.mydefine0)
```

Defines are integers. Their **truth value means "configured"**, not "non-zero": a define with value `0` is truthy, and an unconfigured name evaluates to `False` instead of raising `AttributeError`. So `if defines.X:` is the counterpart of CAPL's `#ifdef X`; compare the value explicitly (`defines.X == 0`) to test it.