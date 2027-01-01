# The geometry engine lives in the shared coypu-engines package: COYPU v0.4.0 with optimization mode 4 corrected.
# Importing this name returns the package module itself, so attribute patches such as ITERATION_HARD_CAP reach the
# engine. See the package README for the rule that governs changes to the engine.
import sys

import coypu_engines.geometry_engine as _engine

sys.modules[__name__] = _engine
