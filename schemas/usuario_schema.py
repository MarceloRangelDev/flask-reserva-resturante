from marshmallow import Schema, fields, validate

class UsuarioSchema(Schema):
    id = fields.UUID(dump_only=True)
    nome = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    email = fields.Email(required=True)
    senha = fields.Str(required=True, load_only=True, validate=validate.Length(min=6))
    tipo = fields.Str(required=True, validate=validate.OneOf(['admin', 'restaurante', 'cliente']))
    ativo = fields.Bool(dump_default=True)
    avatar = fields.Str(allow_none=True)
    criado_em = fields.DateTime(dump_only=True)
    atualizado_em = fields.DateTime(dump_only=True)

    class Meta:
        ordered = True