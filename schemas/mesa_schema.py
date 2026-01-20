from marshmallow import Schema, fields, validate

class MesaSchema(Schema):
    id = fields.UUID(dump_only=True)
    restaurante_id = fields.UUID(required=True)
    numero = fields.Int(required=True, validate=validate.Range(min=1))
    capacidade = fields.Int(required=True, validate=validate.Range(min=1))
    ativa = fields.Bool(dump_default=True)
    criado_em = fields.DateTime(dump_only=True)
    atualizado_em = fields.DateTime(dump_only=True)

    class Meta:
        ordered = True