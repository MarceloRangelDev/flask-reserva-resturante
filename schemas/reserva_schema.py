from marshmallow import Schema, fields, validate

class ReservaSchema(Schema):
    id = fields.UUID(dump_only=True)
    cliente_id = fields.UUID(required=True)
    restaurante_id = fields.UUID(required=True)
    mesa_id = fields.UUID(required=True)
    data_reserva = fields.DateTime(required=True)
    numero_pessoas = fields.Int(required=True, validate=validate.Range(min=1, max=20))
    observacoes = fields.Str(allow_none=True)
    status = fields.Str(
        validate=validate.OneOf(['pendente', 'confirmada', 'cancelada', 'concluida']),
        dump_default='pendente'
    )
    criado_em = fields.DateTime(dump_only=True)
    atualizado_em = fields.DateTime(dump_only=True)

    class Meta:
        ordered = True