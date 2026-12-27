from opendbc.car.structs import CarParams
from opendbc.car.common.conversions import Conversions as CV

SteerControlType = CarParams.SteerControlType


def create_steer_command(packer, steer, steer_req):
  """Creates a CAN message for the Toyota Steer Command."""

  values = {
    "STEER_REQUEST": steer_req,
    "STEER_TORQUE_CMD": steer,
    "SET_ME_1": 1,
  }
  return packer.make_can_msg("STEERING_LKA", 0, values)


def create_lta_steer_command(packer, steer_control_type, steer_angle, steer_req, frame, torque_wind_down):
  """Creates a CAN message for the Toyota LTA Steer Command."""

  values = {
    "COUNTER": frame + 128,
    "SETME_X1": 1,  # suspected LTA feature availability
    # 1 for TSS 2.5 cars, 3 for TSS 2.0. Send based on whether we're using LTA for lateral control
    "SETME_X3": 1 if steer_control_type == SteerControlType.angle else 3,
    "PERCENTAGE": 100,
    "TORQUE_WIND_DOWN": torque_wind_down,
    "ANGLE": 0,
    "STEER_ANGLE_CMD": steer_angle,
    "STEER_REQUEST": steer_req,
    "STEER_REQUEST_2": steer_req,
    "CLEAR_HOLD_STEERING_ALERT": 0,
  }
  return packer.make_can_msg("STEERING_LTA", 0, values)


def create_lta_steer_command_2(packer, frame):
  values = {
    "COUNTER": frame + 128,
  }
  return packer.make_can_msg("STEERING_LTA_2", 0, values)


def create_accel_command(packer, accel, pcm_cancel, permit_braking, standstill_req, lead, acc_type, fcw_alert, distance):
  # TODO: find the exact canceling bit that does not create a chime
  values = {
    "ACCEL_CMD": accel,
    "ACC_TYPE": acc_type,
    "DISTANCE": distance,
    "MINI_CAR": lead,
    "PERMIT_BRAKING": permit_braking,
    "RELEASE_STANDSTILL": not standstill_req,
    "CANCEL_REQ": pcm_cancel,
    "ALLOW_LONG_PRESS": 1,
    "ACC_CUT_IN": fcw_alert,  # only shown when ACC enabled
  }
  return packer.make_can_msg("ACC_CONTROL", 0, values)


def create_accel_command_2(packer, accel):
  values = {
    "ACCEL_CMD": accel,
  }
  return packer.make_can_msg("ACC_CONTROL_2", 0, values)


def create_pcs_commands(packer, accel, active, mass):
  values1 = {
    "COUNTER": 0,
    "FORCE": round(min(accel, 0) * mass * 2),
    "STATE": 3 if active else 0,
    "BRAKE_STATUS": 0,
    "PRECOLLISION_ACTIVE": 1 if active else 0,
  }
  msg1 = packer.make_can_msg("PRE_COLLISION", 0, values1)

  values2 = {
    "DSS1GDRV": min(accel, 0),     # accel
    "PCSALM": 1 if active else 0,  # goes high same time as PRECOLLISION_ACTIVE
    "IBTRGR": 1 if active else 0,  # unknown
    "PBATRGR": 1 if active else 0, # noisy actuation bit?
    "PREFILL": 1 if active else 0, # goes on and off before DSS1GDRV
    "AVSTRGR": 1 if active else 0,
  }
  msg2 = packer.make_can_msg("PRE_COLLISION_2", 0, values2)

  return [msg1, msg2]

# auto brake hold
def create_brake_hold_command(packer, frame, pre_collision_2, brake_hold_active):
  # forward PRE_COLLISION_2 when auto brake hold is not active
  values = pre_collision_2.copy()
  # Loop 50 Hz Is AutoHold Action 'PBRTRGR' 5000ms[ON],40ms[OFF]
  if brake_hold_active:
    values.update({
      "DSS1GDRV": -2.0,
      "PBRTRGR": (frame // 2) % 252 < 250,
    })

  return packer.make_can_msg("PRE_COLLISION_2", 0, values)


def create_acc_cancel_command(packer):
  values = {
    "GAS_RELEASED": 0,
    "CRUISE_ACTIVE": 0,
    "ACC_BRAKING": 0,
    "ACCEL_NET": 0,
    "CRUISE_STATE": 0,
    "CANCEL_REQ": 1,
  }
  return packer.make_can_msg("PCM_CRUISE", 0, values)


def create_fcw_command(packer, fcw):
  values = {
    "PCS_INDICATOR": 1,  # PCS turned off
    "FCW": fcw,
    "SET_ME_X20": 0x20,
    "SET_ME_X10": 0x10,
    "PCS_OFF": 1,
    "PCS_SENSITIVITY": 0,
  }
  return packer.make_can_msg("PCS_HUD", 0, values)


def create_ui_command(packer, steer, chime, left_line, right_line, left_lane_depart, right_lane_depart, mads, stock_lkas_hud):
  depart_ALERT = left_lane_depart or right_lane_depart
  values = {
    "TWO_BEEPS": chime,
    "LDA_ALERT": steer,
    "RIGHT_LINE": 3 if right_lane_depart else 1 if right_line else 2,
    "LEFT_LINE": 3 if left_lane_depart else 1 if left_line else 2,
    "BARRIERS": mads.active,
    "LKAS_STATUS": 3 if depart_ALERT else 2 if mads.active else 1 if mads.enabled else 0,

    # static signals
    "SET_ME_X01": 1,
    "SET_ME_X02": 2,
    "TAKE_CONTROL": 0,
    "REPEATED_BEEPS": 0,
    "LANE_SWAY_FLD": 7,
    "LANE_SWAY_BUZZER": 0,
    "LANE_SWAY_WARNING": 0,
    "LANE_SWAY_SENSITIVITY": 2,
    "LDA_ON_MESSAGE": 0,
    "LDA_SA_TOGGLE": 1,
    "LDA_MESSAGES": 0,
    "LDA_SENSITIVITY": 2,
    "LDA_UNAVAILABLE": 0,
    "LDA_MALFUNCTION": 0,
    "LDA_UNAVAILABLE_QUIET": 0,
    "LDA_FRONT_CAMERA_BLOCKED": 0,
    "ADJUSTING_CAMERA": 0,
    "LDW_EXIST": 1,
  }
  # lane sway functionality
  # not all cars have LKAS_HUD — update with camera values if available
  if len(stock_lkas_hud):
    values.update({s: stock_lkas_hud[s] for s in [
      "SET_ME_X02",
      "LDA_SA_TOGGLE",
      "LDA_ON_MESSAGE",
      "LDA_FRONT_CAMERA_BLOCKED",
      "LANE_SWAY_TOGGLE",
      "LANE_SWAY_FLD",
      "LANE_SWAY_BUZZER",
      "LANE_SWAY_WARNING",
      "LANE_SWAY_SENSITIVITY",
      "LANE_SWAY_TOGGLE",
    ]})
  return packer.make_can_msg("LKAS_HUD", 0, values)

def create_rsa_commands(packer, frame: int, is_metric: bool, v_Ego, speedLimit):
  conversion_factor = CV.KPH_TO_MS if is_metric else CV.MPH_TO_MS
  has_limit = speedLimit.speedLimitValid
  overspeed = has_limit and (v_Ego > speedLimit.speedLimitFinal)
  sign_count = int(has_limit)
  SYNC = ((frame // 100) % 15) + 1
  # RSA0(0x36D)
  values0 = {
    "SET_ME_X1": 1,
    "SYNCID": SYNC,
  }
  # RSA1(0x489)
  values1 = {
    "TSGN1": 1 if has_limit else 0,
    "TSGNHLT1": 1 if overspeed else 0,
    "TSGNGRY1": 0,
    "SPDVAL1": int(round(speedLimit.speedLimit * conversion_factor)) if has_limit else 0,
    "SPLSGN2": 0,
    "SPLSGN1": 0,
    "TSGN2": 0,
    "TSGNHLT2": 0,
    "TSGNGRY2": 0,
    "SPDVAL2": 0,
    "SYNCID1": SYNC,
    "BZRRQ_A": 0,
    "BZRRQ_P": 0,
  }
  # RSA2(0x48A)
  values2 = {
    "TSGN3": 0,
    "TSGNHLT3": 0,
    "TSGNGRY3": 0,
    "SPLSGN4": 0,
    "SPLSGN3": 0,
    "TSGN4": 0,
    "TSGNHLT4": 0,
    "TSGNGRY4": 0,
    "SGNNUMA": 0,
    "SGNNUMP": sign_count,
    "DPSGNREQ": 1 if sign_count > 0 else 0,
    "SYNCID2": SYNC,
    "TSRWMSG": 0,
    "SPDUNT": 1 if is_metric else 0,
  }
  # RSA3(0x48B)
  values3 = {
    "OVSPNTM": 2,
    "NTLVLSPD": 2,
    "OTSGNNTM": 2,
    "TSRMSW": 1,
    "TSREQPD": 1,
    "OVSPVALL": 2,
    "OVSPVALM": 5,
    "OVSPVALH": 10,
    "TSRSPU": 1 if is_metric else 0,
  }
  return [
    packer.make_can_msg("RSA0", 0, values0),
    packer.make_can_msg("RSA1", 0, values1),
    packer.make_can_msg("RSA2", 0, values2),
    packer.make_can_msg("RSA3", 0, values3),
  ]

def create_cruise_buttons(packer, accel=False, decel=False):
  values = {
    "CRUISE_RES_BTN": accel,
    "CRUISE_SET_BTN": decel,
  }
  return packer.make_can_msg("CLUTCH", 0, values)

def toyota_checksum(address: int, sig, d: bytearray) -> int:
  s = len(d)
  addr = address
  while addr:
    s += addr & 0xFF
    addr >>= 8
  for i in range(len(d) - 1):
    s += d[i]
  return s & 0xFF
