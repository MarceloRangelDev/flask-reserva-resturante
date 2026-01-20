from marshmallow import Schema, fields, validate

class RestauranteSchema(Schema):
    id = fields.UUID(dump_only=True)
    usuario_id = fields.UUID(required=True)
    nome = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    endereco = fields.Str(required=True)
    cidade = fields.Str(required=True)
    telefone = fields.Str(validate=validate.Length(max=20))
    horario_abertura = fields.Str(validate=validate.Length(max=5))
    horario_fechamento = fields.Str(validate=validate.Length(max=5))
    capacidade_mesas = fields.Int(validate=validate.Range(min=1))
    avatar = fields.Str(allow_none=True)
    criado_em = fields.DateTime(dump_only=True)
    atualizado_em = fields.DateTime(dump_only=True)

    class Meta:
        ordered = True