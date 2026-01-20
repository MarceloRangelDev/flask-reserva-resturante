from marshmallow import Schema, fields, validate

class ClienteSchema(Schema):
    id = fields.UUID(dump_only=True)
    usuario_id = fields.UUID(required=True)
    telefone = fields.Str(validate=validate.Length(max=20), allow_none=True)
    endereco = fields.Str(allow_none=True)
    cidade = fields.Str(allow_none=True)
    criado_em = fields.DateTime(dump_only=True)
    atualizado_em = fields.DateTime(dump_only=True)

    class Meta:
        ordered = True