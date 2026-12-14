# This file is part of Jeedom.
#
# Jeedom is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
#
# Jeedom is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Jeedom. If not, see <http://www.gnu.org/licenses/>.

"""Types de machine pris en charge par le démon.

La clé est l'identifiant de type enregistré dans la configuration de
l'équipement Jeedom (core/config/machines/<type>.json côté PHP).
"""

from .snapmaker2 import Snapmaker2Machine
from .u1 import U1Machine

MACHINE_CLASSES = {cls.TYPE: cls for cls in (Snapmaker2Machine, U1Machine)}
