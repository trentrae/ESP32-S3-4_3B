"""property_panel - the panel's shared C++ helpers as an ESPHome component.

The only thing this component does is put panel.h into the build, early.

It exists instead of `esphome: includes: [panel.h]` for two reasons:

  * `includes:` resolves against the main config's folder. A config adopted in
    the ESPHome Device Builder pulls this repo as a remote package, so the
    header is not there - but an external component fetched from GitHub is.
  * `includes:` lands at the very end of main.cpp. The panel keeps its
    configuration in a restoring global of type panel::Config, whose
    declaration needs the header first. CORE priority runs before globals.

Use it with an empty block:

    property_panel:
"""
import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.core import CoroPriority, coroutine_with_priority

CODEOWNERS = ["@trentrae"]

CONFIG_SCHEMA = cv.Schema({})


@coroutine_with_priority(CoroPriority.CORE)
async def to_code(config):
    cg.add_global(
        cg.RawStatement('#include "esphome/components/property_panel/panel.h"')
    )
