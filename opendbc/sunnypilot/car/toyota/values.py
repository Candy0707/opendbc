"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from collections import namedtuple
from enum import IntFlag
from opendbc.car import structs

ButtonType = structs.CarState.ButtonEvent.Type
Button = namedtuple('Button', ['event_type', 'can_addr', 'can_msg', 'values'])


def get_buttons():
  return [
    Button(ButtonType.leftBlinker, "BLINKERS_STATE", "TURN_SIGNALS", [1]),
    Button(ButtonType.rightBlinker, "BLINKERS_STATE", "TURN_SIGNALS", [2]),
    Button(ButtonType.accelCruise, "CLUTCH", "CRUISE_RES_BTN", [1]),
    Button(ButtonType.decelCruise, "CLUTCH", "CRUISE_SET_BTN", [1]),
    Button(ButtonType.cancel, "CLUTCH", "CRUISE_CANCEL_BTN", [1]),
    Button(ButtonType.mainCruise, "CLUTCH", "CRUISE_ENABLED", [1]),
    Button(ButtonType.setCruise, "CLUTCH", "CRUISE_SET_BTN", [1]),
    Button(ButtonType.resumeCruise, "CLUTCH", "CRUISE_RES_BTN", [1]),
  ]

class ToyotaFlagsSP(IntFlag):
  SMART_DSU = 1
  RADAR_CAN_FILTER = 2
  ZSS = 4
  STOCK_LONGITUDINAL = 8
  STOP_AND_GO_HACK = 16
  TSS2_SMOOTH = 32
  ENHANCED_BSM = 64
  USING_ANGLE_CONTROL = 128
  AUTO_BRAKE_HOLD = 256
  AUTO_BRAKE_HOLD_SPEED = 512


# kiBP, kiV for the PCM accel PID with TSS2_SMOOTH
TSS2_SMOOTH_KI = ([0., 3., 5., 10., 25., 36.], [0.46, 0.46, 0.31, 0.22, 0.20, 0.19])


class ToyotaSafetyFlagsSP:
  DEFAULT = 0
  UNSUPPORTED_DSU = 1
  GAS_INTERCEPTOR = 2
  ENHANCED_BSM = 4
