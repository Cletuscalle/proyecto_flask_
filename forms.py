from flask_wtf import Form
from wtforms import StringField, SubmitField, SelectField, validators

class EmpleadoForm(Form):
    # Datos del Empleado
    nombre = StringField("Nombre", [validators.DataRequired(message="El nombre es obligatorio")])
    email = StringField("Email", [validators.DataRequired(message="El correo electrónico es obligatorio")])
    dept_id = SelectField("Departamento")
    
    # Datos del primer Dispositivo (Opcionales al crear)
    tipo_disp = StringField("Tipo de primer dispositivo (PC, Móvil...)")
    marca_disp = StringField("Marca del dispositivo")
    
    submit = SubmitField('Guardar Empleado')

class DispositivoForm(Form):
    tipo = StringField("Tipo", [validators.DataRequired(message="El tipo de equipo es obligatorio")])
    marca = StringField("Marca", [validators.DataRequired(message="La marca es obligatoria")])
    empleado_id = SelectField("Asignar a")
    submit = SubmitField('Añadir Dispositivo')