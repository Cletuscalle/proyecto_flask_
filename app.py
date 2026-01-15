from flask import Flask, render_template, request, redirect, url_for, flash
import os

from bbdd.model import db, Departamento, Empleado, Dispositivo, Usuario
from forms import EmpleadoForm, DispositivoForm

from flask_login import LoginManager, login_user, logout_user, login_required, current_user

# Inicialización de la aplicación Flask
app = Flask(__name__)

# Ruta absoluta para la base de datos
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.abspath(os.curdir)}/bbdd/inventario.db"

# Clave secreta para cifrar sesiones y cookies
app.config['SECRET_KEY'] = 'key_secret_2026' 

# Depuración
app.config['DEBUG'] = True

# Vinculación de la base de datos con la aplicación
db.init_app(app)

# Configuración login
login_manager = LoginManager()
login_manager.init_app(app)

# Si no estás logueado, te redirige al login
login_manager.login_view = "login"

# Mensaje que nos saldrá para iniciar sesión
login_manager.login_message = "Inicia sesión para entrar a la página"
login_manager.login_message_category = "info"

# Carga los datos del usuario desde la base de datos usando su ID
@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Obtenemos los datos del formulario de login
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Buscamos el usuario en la base de datos
        user = Usuario.query.filter_by(username=username).first()
        
        # Validación de usuario
        if user and user.password == password:
            login_user(user) # Crea la sesión del usuario
            return redirect(url_for('index'))
        
        # Mensaje de error si las credenciales fallan
        flash('Usuario o contraseña incorrectos')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Comprobación de que el nombre de usuario no exista
        if Usuario.query.filter_by(username=username).first():
            flash('El nombre de usuario ya existe')
            return redirect(url_for('register'))
        
        # Creación del nuevo usuario
        nuevo_usuario = Usuario(username=username, password=password)
        db.session.add(nuevo_usuario)
        db.session.commit()
        flash('Usuario registrado con éxito. Ya puedes iniciar sesión.')
        return redirect(url_for('login'))
        
    return render_template('login.html', registro=True)

@app.route('/logout')
@login_required # Solo usuarios logueados pueden cerrar sesión
def logout():
    logout_user() # Elimina la sesión actual
    return redirect(url_for('login'))

@app.route('/')
@login_required # Protege la página principal
def index():
    # Búsqueda por nombre de empleado
    busqueda = request.args.get('search', '')
    if busqueda:
        empleados = Empleado.query.filter(Empleado.nombre.contains(busqueda)).all()
    else:
        empleados = Empleado.query.all()
    return render_template("list.html", tasks=empleados)

@app.route('/empleado/<int:id>/detalle/')
@login_required
def detalles(id):
    # Obtiene un empleado por su ID o devuelve error 404 si no existe
    empleado = Empleado.query.get_or_404(id)
    return render_template("details.html", empleado=empleado)

@app.route('/empleado/nuevo/', methods=['GET', 'POST'])
@login_required
def anadir():
    formulario = EmpleadoForm(request.form, csrf_enabled=False)
    # Carga los departamentos disponibles en el desplegable
    formulario.dept_id.choices = [(str(d.id), d.nombre) for d in Departamento.query.all()]
    
    if request.method == 'POST' and formulario.validate():
        # Crea el objeto Empleado con los datos validados
        nuevo_emp = Empleado(
            nombre=formulario.nombre.data, 
            email=formulario.email.data, 
            dept_id=int(formulario.dept_id.data)
        )
        db.session.add(nuevo_emp)
        db.session.commit() # Guarda para obtener el ID del nuevo empleado
        
        # Si el usuario introduce datos de un dispositivo inicial, se crea también
        if formulario.tipo_disp.data and formulario.marca_disp.data:
            nuevo_disp = Dispositivo(tipo=formulario.tipo_disp.data, marca=formulario.marca_disp.data, empleado_id=nuevo_emp.id)
            db.session.add(nuevo_disp)
            db.session.commit()
        return redirect("/")
    return render_template('editar_crear.html', formulario=formulario, titulo="Nuevo Empleado")

@app.route('/empleado/<int:id>/editar/', methods=['GET', 'POST'])
@login_required
def editar(id):
    empleado = Empleado.query.get_or_404(id)
    
    if request.method == 'GET':
        formulario = EmpleadoForm(csrf_enabled=False)
        formulario.dept_id.choices = [(str(d.id), d.nombre) for d in Departamento.query.all()]
        formulario.nombre.data = empleado.nombre
        formulario.email.data = empleado.email
        formulario.dept_id.data = str(empleado.dept_id)
        return render_template('editar_crear.html', formulario=formulario, titulo="Editar Empleado")
    
    formulario = EmpleadoForm(request.form, csrf_enabled=False)
    formulario.dept_id.choices = [(str(d.id), d.nombre) for d in Departamento.query.all()]
    if formulario.validate():
        empleado.nombre = formulario.nombre.data
        empleado.email = formulario.email.data
        empleado.dept_id = int(formulario.dept_id.data)
        db.session.commit()
        return redirect("/")
    return render_template('editar_crear.html', formulario=formulario, titulo="Editar Empleado")

@app.route('/empleado/<int:id>/eliminar')
@login_required
def eliminar_ruta(id):
    # Borra primero los dispositivos asociados
    Dispositivo.query.filter(Dispositivo.empleado_id == id).delete()
    # Borra al empleado
    Empleado.query.filter(Empleado.id == id).delete()
    db.session.commit()
    return redirect("/")

@app.route('/dispositivo/nuevo/', methods=['GET', 'POST'])
@login_required
def nuevo_dispositivo():
    formulario = DispositivoForm(request.form, csrf_enabled=False)
    # Carga la lista de empleados para asignar el dispositivo
    formulario.empleado_id.choices = [(str(e.id), e.nombre) for e in Empleado.query.all()]
    
    if request.method == 'POST' and formulario.validate():
        nuevo_disp = Dispositivo(
            tipo=formulario.tipo.data, 
            marca=formulario.marca.data, 
            empleado_id=int(formulario.empleado_id.data)
        )
        db.session.add(nuevo_disp)
        db.session.commit()
        return redirect("/")
    return render_template('editar_crear.html', formulario=formulario, titulo="Nuevo Dispositivo")

@app.route('/dispositivo/<int:id>/eliminar')
@login_required
def eliminar_dispositivo(id):
    disp = Dispositivo.query.get_or_404(id)
    id_emp = disp.empleado_id
    db.session.delete(disp) # Elimina el dispositivo específico
    db.session.commit()
    # Redirige de vuelta a la ficha del empleado que era dueño del equipo
    return redirect(url_for('detalles', id=id_emp))