from sqlalchemy.ext.asyncio import AsyncSession

from apps.modules.record.schemas import SMSSendRecord, SMSSendRecordSimpleOut
from core.crud import DalBase


class SMSSendRecordDal(DalBase):

    def __init__(self, db: AsyncSession):
        super(SMSSendRecordDal, self).__init__()
        self.db = db
        self.model = SMSSendRecord
        self.schema = SMSSendRecordSimpleOut