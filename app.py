# 3. FUNCIÓN PARA GUARDAR ERROR O SUGERENCIA
def guardar_feedback(tipo, titulo, descripcion, usuario=None):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO feedback (tipo, titulo, descripcion, usuario) VALUES (%s, %s, %s, %s)",
        (tipo, titulo, descripcion, usuario)
    )
    conexion.commit()
    cursor.close()
    conexion.close()


# 4. FUNCIÓN PARA LISTAR ERRORES Y SUGERENCIAS
def obtener_feedback():
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, tipo, titulo, descripcion, usuario, fecha FROM feedback ORDER BY fecha DESC"
    )
    registros = cursor.fetchall()
    cursor.close()
    conexion.close()
    return registros


# PANTALLA 3: ERRORES Y SUGERENCIAS
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        tipo = request.form['tipo']
        titulo = request.form['titulo'].strip()
        descripcion = request.form['descripcion'].strip()
        usuario = request.form.get('usuario') or None

        if not titulo or not descripcion:
            return render_template(
                'feedback.html',
                error='Completá el título y la descripción.',
                registros=obtener_feedback()
            )

        guardar_feedback(tipo, titulo, descripcion, usuario)
        return redirect('/feedback')

    return render_template('feedback.html', registros=obtener_feedback())
