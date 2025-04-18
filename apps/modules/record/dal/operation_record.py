from motor.motor_asyncio import AsyncIOMotorDatabase

from apps.modules.record.schemas import OperationRecordSimpleOut
from core.mongo_manage import MongoManage


class OperationRecordDal(MongoManage):

    def __init__(self, db: AsyncIOMotorDatabase):
        super(OperationRecordDal, self).__init__()
        self.db = db
        self.collection = db["operation_record"]
        self.schema = OperationRecordSimpleOut
        self.is_object_id = True