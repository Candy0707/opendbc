from opendbc.car import structs
from opendbc.car.can_definitions import CanData
from opendbc.car.toyota import toyotacan

from opendbc.sunnypilot.car.intelligent_cruise_button_management_interface_base import IntelligentCruiseButtonManagementInterfaceBase

ButtonType = structs.CarState.ButtonEvent.Type
SendButtonState = structs.IntelligentCruiseButtonManagement.SendButtonState

class IntelligentCruiseButtonManagementInterface(IntelligentCruiseButtonManagementInterfaceBase):
  def __init__(self, CP, CP_SP):
    super().__init__(CP, CP_SP)

  def update_icbm(self, CS, CC_SP, packer, frame) -> list[CanData]:
    can_sends = []
    self.frame = frame
    self.CC_SP = CC_SP
    self.ICBM = CC_SP.intelligentCruiseButtonManagement

    if self.ICBM.sendButton != SendButtonState.none:
      accel = self.ICBM.sendButton == SendButtonState.increase
      decel = self.ICBM.sendButton == SendButtonState.decrease
      can_sends.append(toyotacan.create_cruise_buttons(packer, accel=accel, decel=decel))

    return can_sends