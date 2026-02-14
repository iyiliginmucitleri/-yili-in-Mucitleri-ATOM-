"""
Envanter schema tanımlamaları
"""
from marshmallow import Schema, fields, validate
from models.inventory import InventoryModel

class InventoryItemSchema(Schema):
    """Envanter öğesi şeması"""
    _id = fields.Str(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    category = fields.Str(required=True, validate=validate.OneOf(InventoryModel.CATEGORIES))
    workshop = fields.Str(required=True, validate=validate.OneOf(InventoryModel.WORKSHOPS))
    quantity = fields.Int(required=True, validate=validate.Range(min=0))
    unit = fields.Str(missing="Adet")
    condition = fields.Str(validate=validate.OneOf(InventoryModel.CONDITION))
    status = fields.Str(validate=validate.OneOf(InventoryModel.BORROW_STATUS))
    location = fields.Str()
    description = fields.Str()
    serialNumber = fields.Str()
    purchaseDate = fields.Str()
    purchasePrice = fields.Float(validate=validate.Range(min=0))
    supplier = fields.Str()
    imageUrl = fields.Str()
    createdAt = fields.DateTime(dump_only=True)
    updatedAt = fields.DateTime(dump_only=True)
    createdBy = fields.Str(dump_only=True)
    lastCheckedDate = fields.DateTime(dump_only=True)
    lastCheckedBy = fields.Str(dump_only=True)

class BorrowRecordSchema(Schema):
    """Ödünç alma kaydı şeması"""
    _id = fields.Str(dump_only=True)
    itemId = fields.Str(required=True)
    itemName = fields.Str(required=True)
    borrowerName = fields.Str(required=True)
    borrowerEmail = fields.Email(required=True)
    borrowerPhone = fields.Str()
    department = fields.Str()
    quantity = fields.Int(required=True, validate=validate.Range(min=1))
    borrowDate = fields.DateTime(dump_only=True)
    expectedReturnDate = fields.Str(required=True)
    actualReturnDate = fields.DateTime(dump_only=True)
    borrowPhotos = fields.List(fields.Str())
    returnPhotos = fields.List(fields.Str())
    borrowCondition = fields.Str(validate=validate.OneOf(InventoryModel.CONDITION))
    returnCondition = fields.Str(validate=validate.OneOf(InventoryModel.CONDITION))
    notes = fields.Str()
    status = fields.Str(dump_only=True)
    createdAt = fields.DateTime(dump_only=True)
    updatedAt = fields.DateTime(dump_only=True)
    approvedBy = fields.Str(dump_only=True)
    returnedBy = fields.Str(dump_only=True)

class MonthlyCheckSchema(Schema):
    """Aylık kontrol şeması"""
    _id = fields.Str(dump_only=True)
    workshop = fields.Str(required=True, validate=validate.OneOf(InventoryModel.WORKSHOPS))
    checkDate = fields.DateTime(dump_only=True)
    checkedBy = fields.Str(dump_only=True)
    items = fields.List(fields.Dict())
    totalItems = fields.Int(dump_only=True)
    discrepancies = fields.List(fields.Dict())
    notes = fields.Str()
    status = fields.Str(dump_only=True)
    createdAt = fields.DateTime(dump_only=True)
