from sqlalchemy.ext.asyncio import AsyncSession

from apps.modules.system.models import DictDetails
from apps.modules.system.schemas import DictDetailsSimpleOut
from core.crud import DalBase


class DictDetailsDal(DalBase):

    def __init__(self, db: AsyncSession):
        super(DictDetailsDal, self).__init__()
        self.db = db
        self.model = DictDetails
        self.schema = DictDetailsSimpleOut