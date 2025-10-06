from enum import Enum


class UnitState(Enum):
    OPERATING = 'operating'
    SINKING = 'sinking'  # Unit is combat ineffective, dead in water, and taking on water, either the crew is still on board and/or heroic efforts might save ship. checks must be made each minute to discover if the ship has sunk. Damage control efforts must be tracked to determine if the ship will be sunk this time, and even possiblely the ship could be restored to operating. Further, the ship could be salavaged (by any side with the will and capability), and finally, the ships crew could be rescued or captured. The only weapons a sinking ship might be able to use are manual weapons, like 50 cal machine guns, small arms, and mechanical anti-aircraft weapons.
    SUNK = 'sunk' # this is destroyed, and may no longer do any active operations. At the most, we might track the state of the surviving crew, to determine if they are rescued/captured.
