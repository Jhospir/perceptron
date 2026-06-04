from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os

app = FastAPI()

class TrainingRequest(BaseModel):
    w0: float
    w1: float
    w2: float
    alpha: float
    bias_input: int
    table_type: str
    data_type: str

@app.get("/", response_class=HTMLResponse)
async def read_root():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Entrenamiento de Perceptrón</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }
            
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            
            .header p {
                font-size: 1.1em;
                opacity: 0.9;
            }
            
            .content {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                padding: 30px;
            }
            
            .panel {
                background: #f8f9fa;
                border-radius: 8px;
                padding: 20px;
                border: 1px solid #e0e0e0;
            }
            
            .panel h2 {
                color: #667eea;
                margin-bottom: 10px;
                font-size: 1.4em;
            }
            
            .form-group {
                margin-bottom: 9px;
            }
            
            .form-group label {
                display: block;
                margin-bottom: 5px;
                color: #333;
                font-weight: 600;
                font-size: 0.95em;
            }
            
            .form-group input,
            .form-group select {
                width: 100%;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 1em;
                transition: border-color 0.3s;
            }
            
            .form-group input:focus,
            .form-group select:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }
            
            .form-row {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
            }
            
            .radio-group {
                display: flex;
                gap: 15px;
                margin-top: 8px;
            }
            
            .radio-group label {
                display: flex;
                align-items: center;
                margin-bottom: 0;
                cursor: pointer;
                font-weight: normal;
            }
            
            .radio-group input {
                width: auto;
                margin-right: 5px;
            }
            
            .button-group {
                margin-top: 20px;
                display: flex;
                gap: 10px;
            }
            
            button {    
                flex: 1;
                padding: 12px 20px;
                border: none;
                border-radius: 5px;
                font-size: 1em;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
            }
            
            .btn-train {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            
            .btn-train:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            
            .btn-reset {
                background: #e0e0e0;
                color: #333;
            }
            
            .btn-reset:hover {
                background: #d0d0d0;
            }
            
            .results-panel {
                grid-column: span 2;
            }
            
            .table-display {
                background: white;
                border: 2px solid #667eea;
                border-radius: 8px;
                padding: 15px;
                margin-bottom: 15px;
                font-family: 'Courier New', monospace;
                font-size: 0.9em;
                line-height: 1.6;
                overflow-x: auto;
                white-space: pre;
            }
            
            .log-area {
                background: #1e1e1e;
                color: #d4d4d4;
                border-radius: 8px;
                padding: 15px;
                font-family: 'Courier New', monospace;
                font-size: 0.85em;
                line-height: 1.5;
                max-height: 400px;
                overflow-y: auto;
                white-space: pre-wrap;
                word-wrap: break-word;
            }
            
            .status {
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 15px;
                font-weight: 600;
                text-align: center;
            }
            
            .status.success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            
            .status.error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            
            .status.info {
                background: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }
            
            .status.hidden {
                display: none;
            }
            
            .weights-box {
                background: white;
                border-left: 4px solid #667eea;
                border-radius: 8px;
                padding: 15px;
                margin-top: 10px;
                font-family: 'Courier New', monospace;
                white-space: pre-wrap;
            }
            
            .loading {
                display: none;
                text-align: center;
                padding: 20px;
            }
            
            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 0 auto 10px;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            @media (max-width: 768px) {
                .content {
                    grid-template-columns: 1fr;
                }
                .results-panel {
                    grid-column: span 1;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header" >
                <h1>🧠 Entrenamiento de Perceptrón</h1>
                <p>Aplicación Interactiva para Entrenar Perceptrones</p>
            </div>
            
            <div class="content">
                <!-- Panel de Entrada -->
                <div class="panel">
                    <h2>Parámetros de Entrada</h2>
                    <style>
                        .input-grid {
                            display: grid;
                            /* Columnas compactas: 40% / 30% / 30% */
                            grid-template-columns: 40% 30% 30%;
                            gap: 4px;
                            align-items: start;
                        }

                        .small-status {
                            font-weight: 700;
                            color: #667eea;
                            text-align: right;
                            margin-bottom: 6px;
                        }

                        /* Botones ocupan toda la anchura disponible en el panel */
                        .panel > .button-group {
                            margin-top: 12px;
                            display: flex;
                            gap: 12px;
                        }

                        @media (max-width: 768px) {
                            .input-grid {
                                grid-template-columns: 1fr;
                            }
                            .small-status { text-align: left; }
                        }
                    </style>

                    <div class="input-grid">
                        <div class="input-left">
                            <div class="form-group">
                                <label>Peso W0 (Bias):</label>
                                <input type="number" id="w0" value="0" step="0.01">
                            </div>
                            <div class="form-group">
                                <label>Peso W1:</label>
                                <input type="number" id="w1" value="0" step="0.01">
                            </div>
                            <div class="form-group">
                                <label>Peso W2:</label>
                                <input type="number" id="w2" value="0" step="0.01">
                            </div>
                        </div>

                        <div class="input-center">
                            <div class="form-group">
                                <label>Factor de Aprendizaje (α):</label>
                                <input type="number" id="alpha" value="0.5" step="0.01">
                            </div>
                            <div class="form-group">
                                <label>Entrada de Sesgo:</label>
                                <div class="radio-group">
                                    
                                    <label><input type="radio" name="bias" value="1" checked> +1 </label>
                                    
                                    <label><input type="radio" name="bias" value="-1"> -1 </label>
                                </div>
                            </div>
                        </div>

                        <div class="input-right">
                            <div class="small-status">Resultados: <span id="miniStatus">No entrenado</span></div>
                            <div class="form-group">
                                <label>Tabla de Verdad:</label>
                                <select id="tableType">
                                    <option value="AND">AND</option>
                                    <option value="OR">OR</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label>Representación:</label>
                                <select id="dataType">
                                    <option value="Bipolar (-1, 1)">Bipolar (-1, 1)</option>
                                    <option value="Binario (0, 1)">Binario (0, 1)</option>
                                </select>
                            </div>
                        </div>
                    </div>

                    <div class="button-group" style="margin-top:14px;">
                        <button class="btn-train" onclick="trainPerceptron()">Iniciar Entrenamiento</button>
                        <button class="btn-reset" onclick="resetForm()">Limpiar</button>
                    </div>
                </div>
                
                <!-- Panel de Tabla -->
                <div class="panel">
                    <h2>Tabla Seleccionada</h2>
                    <div class="table-display" id="tableDisplay"></div>
                    <div id="status" class="status hidden"></div>
                    <div id="weightsBox" class="weights-box" style="display: none;"></div>
                </div>
                
                <!-- Panel de Resultados -->
                <div class="panel results-panel">
                    <h2>Resultados Paso a Paso</h2>
                    <div id="loading" class="loading">
                        <div class="spinner"></div>
                        <p>Entrenando perceptrón...</p>
                    </div>
                    <div class="log-area" id="logArea"></div>
                </div>
            </div>
        </div>
        
        <script>
            const API_URL = '/api';
            
            function updateTableDisplay() {
                const tableType = document.getElementById('tableType').value;
                const dataType = document.getElementById('dataType').value;
                const biasVal = document.querySelector('input[name="bias"]:checked').value;
                
                const isBipolar = dataType.includes('Bipolar');
                const nVal = isBipolar ? '-1' : ' 0';
                const biasStr = biasVal > 0 ? ` ${biasVal}` : `${biasVal}`;
                
                let tableText = '';
                const typeStr = isBipolar ? 'Bipolar' : 'Binaria';
                
                if (tableType === 'AND') {
                    tableText = `TABLA AND (${typeStr})
--------------------------
 x0 | x1 | x2 | Yd 
--------------------------
 ${biasStr} |  1 |  1 |  1 
 ${biasStr} |  1 | ${nVal} | ${nVal} 
 ${biasStr} | ${nVal} |  1 | ${nVal} 
 ${biasStr} | ${nVal} | ${nVal} | ${nVal} `;
                } else {
                    tableText = `TABLA OR  (${typeStr})
--------------------------
 x0 | x1 | x2 | Yd 
--------------------------
 ${biasStr} |  1 |  1 |  1 
 ${biasStr} |  1 | ${nVal} |  1 
 ${biasStr} | ${nVal} |  1 |  1 
 ${biasStr} | ${nVal} | ${nVal} | ${nVal} `;
                }
                
                document.getElementById('tableDisplay').textContent = tableText;
            }
            
            function hideStatus() {
                document.getElementById('status').classList.add('hidden');
                document.getElementById('weightsBox').style.display = 'none';
            }
            
            function showStatus(message, type) {
                const statusEl = document.getElementById('status');
                statusEl.textContent = message;
                statusEl.className = `status ${type}`;
            }
            
            async function trainPerceptron() {
                hideStatus();
                document.getElementById('logArea').textContent = '';
                
                const w0 = parseFloat(document.getElementById('w0').value);
                const w1 = parseFloat(document.getElementById('w1').value);
                const w2 = parseFloat(document.getElementById('w2').value);
                const alpha = parseFloat(document.getElementById('alpha').value);
                const biasInput = parseInt(document.querySelector('input[name="bias"]:checked').value);
                const tableType = document.getElementById('tableType').value;
                const dataType = document.getElementById('dataType').value;
                
                if (isNaN(w0) || isNaN(w1) || isNaN(w2) || isNaN(alpha)) {
                    showStatus('Error: Por favor ingresa valores numéricos válidos', 'error');
                    return;
                }
                
                document.getElementById('miniStatus').textContent = 'Entrenando...';
                document.getElementById('loading').style.display = 'block';
                
                try {
                    const response = await fetch(`${API_URL}/train`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            w0, w1, w2, alpha, bias_input: biasInput, table_type: tableType, data_type: dataType
                        })
                    });
                    
                    if (!response.ok) {
                        throw new Error('Error en la solicitud');
                    }
                    
                    const data = await response.json();
                    
                    document.getElementById('logArea').textContent = data.log;
                    
                    if (data.success) {
                        document.getElementById('miniStatus').textContent = 'Entrenado';
                        showStatus(`✓ Entrenamiento exitoso (${data.epochs} iteraciones)`, 'success');
                        const weightsBox = document.getElementById('weightsBox');
                        weightsBox.textContent = `PESOS FINALES
w0 = ${data.final_w0.toFixed(4)}
w1 = ${data.final_w1.toFixed(4)}
w2 = ${data.final_w2.toFixed(4)}
Iteraciones: ${data.epochs}
Tabla: ${data.table_type}`;
                        weightsBox.style.display = 'block';
                    } else {
                        document.getElementById('miniStatus').textContent = 'No convergó';
                        showStatus(`⚠ No convergió después de ${data.epochs} iteraciones`, 'error');
                    }
                } catch (error) {
                    document.getElementById('miniStatus').textContent = 'Error';
                    showStatus(`Error: ${error.message}`, 'error');
                } finally {
                    document.getElementById('loading').style.display = 'none';
                }
            }
            
            function resetForm() {
                document.getElementById('w0').value = '0';
                document.getElementById('w1').value = '0';
                document.getElementById('w2').value = '0';
                document.getElementById('alpha').value = '0.5';
                document.querySelector('input[name="bias"][value="1"]').checked = true;
                document.getElementById('tableType').value = 'AND';
                document.getElementById('dataType').value = 'Bipolar (-1, 1)';
                document.getElementById('logArea').textContent = '';
                hideStatus();
                document.getElementById('miniStatus').textContent = 'No entrenado';
                updateTableDisplay();
            }
            
            // Event listeners
            document.getElementById('tableType').addEventListener('change', updateTableDisplay);
            document.getElementById('dataType').addEventListener('change', updateTableDisplay);
            document.querySelectorAll('input[name="bias"]').forEach(radio => {
                radio.addEventListener('change', updateTableDisplay);
            });
            
            // Initialize
            updateTableDisplay();
        </script>
    </body>
    </html>
    """

@app.post("/api/train")
async def train_perceptron(request: TrainingRequest):
    w0, w1, w2 = request.w0, request.w1, request.w2
    alpha = request.alpha
    bias_val = request.bias_input
    table_type = request.table_type
    data_type = request.data_type
    
    is_bipolar = "Bipolar" in data_type
    n = -1.0 if is_bipolar else 0.0
    
    # Data (x1, x2, target)
    if table_type == "AND":
        data = [
            (1.0, 1.0, 1.0),
            (1.0, n, n),
            (n, 1.0, n),
            (n, n, n)
        ]
    else:  # OR
        data = [
            (1.0, 1.0, 1.0),
            (1.0, n, 1.0),
            (n, 1.0, 1.0),
            (n, n, n)
        ]
    
    log_lines = []
    
    def log(msg):
        log_lines.append(msg)
    
    log("ENTRENAMIENTO DEL PERCEPTRÓN")
    log("=" * 85 + "\n")
    log("Regla de entrenamiento aplicada:")
    log("Si un patrón genera error diferente de 0, se actualizan los pesos y se vuelve nuevamente al patrón 1.")
    log("El entrenamiento termina cuando todos los patrones tienen error 0 de forma consecutiva.\n")
    
    log("Pesos iniciales:")
    log(f"w0 = {w0:.3f}")
    log(f"w1 = {w1:.3f}")
    log(f"w2 = {w2:.3f}\n")
    log(f"Tasa de aprendizaje α = {alpha}")
    log("Iteraciones máximas como límite de seguridad = 100\n\n")
    
    max_epochs = 100
    epoch = 1
    learned = False
    
    while epoch <= max_epochs and not learned:
        log(f"ITERACIÓN {epoch}")
        log("-" * 85 + "\n")
        
        error_found = False
        
        for idx, (x1, x2, t) in enumerate(data):
            log(f"Patrón {idx+1}")
            log(f"Entradas: x0={bias_val:.1f} x1={x1:.1f} x2={x2:.1f} ")
            log(f"Salida deseada Yd = {t:.1f}")
            
            # Calculate net
            net = (w0 * bias_val) + (w1 * x1) + (w2 * x2)
            log(f"y_in = ({w0:.4f}*{bias_val:.1f}) + ({w1:.4f}*{x1:.1f}) + ({w2:.4f}*{x2:.1f})")
            log(f"y_in = {net:.4f}")
            
            # Activation function
            y = 1.0 if net >= 0 else n
            
            log("Función de activación:")
            log("Si y_in >= 0 entonces y = 1.0")
            log(f"Si y_in < 0 entonces y = {n}")
            log(f"Salida obtenida y = {y}")
            
            # Error
            error = t - y
            log(f"Error = Yd - y = {t:.1f} - {y} = {error:.1f}")
            
            if error != 0:
                log("\nComo el error es diferente de 0, se actualizan los pesos:")
                w0_new = w0 + alpha * error * bias_val
                w1_new = w1 + alpha * error * x1
                w2_new = w2 + alpha * error * x2
                
                log(f"w0 = {w0:.4f} + ({alpha} * {error:.1f} * {bias_val:.1f}) = {w0_new:.4f}")
                log(f"w1 = {w1:.4f} + ({alpha} * {error:.1f} * {x1:.1f}) = {w1_new:.4f}")
                log(f"w2 = {w2:.4f} + ({alpha} * {error:.1f} * {x2:.1f}) = {w2_new:.4f}\n")
                
                w0, w1, w2 = w0_new, w1_new, w2_new
                
                log(f"Pesos actualizados: w0={w0:.4f} w1={w1:.4f} w2={w2:.4f} \n")
                log("Como hubo error, se regresa nuevamente al patrón 1.\n\n")
                error_found = True
                break
            else:
                log("Error = 0, los pesos no cambian y se pasa al siguiente patrón.\n")
        
        if not error_found:
            learned = True
        
        epoch += 1
    
    log("=" * 85)
    
    if learned:
        log("RESULTADO FINAL")
        log("El perceptrón aprendió correctamente.")
        log(f"Cantidad de iteraciones: {epoch - 1}")
        log(f"Tabla utilizada: {table_type} ({'Bipolar' if is_bipolar else 'Binaria'})")
        log("Todos los patrones fueron evaluados consecutivamente con error 0.\n\n")
        
        log("PESOS FINALES")
        log("-" * 85)
        log(f"w0 = {w0:.4f}")
        log(f"w1 = {w1:.4f}")
        log(f"w2 = {w2:.4f}\n")
        
        log("PRUEBA FINAL CON LOS PESOS OBTENIDOS")
        log("-" * 85)
        for idx, (x1, x2, t) in enumerate(data):
            net = (w0 * bias_val) + (w1 * x1) + (w2 * x2)
            y = 1.0 if net >= 0 else n
            error = t - y
            log(f"Patrón {idx+1}: x0={bias_val:.1f} x1={x1:.1f} x2={x2:.1f}  =>  y_in={net:.4f},\t\tverificado={y}, \t\terror={error:.1f}")
        log("\nConclusión:")
        log("Todos los patrones fueron clasificados correctamente.")
        
        return {
            "success": True,
            "log": "\n".join(log_lines),
            "epochs": epoch - 1,
            "final_w0": w0,
            "final_w1": w1,
            "final_w2": w2,
            "table_type": table_type
        }
    else:
        log(f"Entrenamiento detenido: No convergió después de {max_epochs} iteraciones.")
        log(f"Esto puede suceder si los datos no son linealmente separables o el factor de aprendizaje no es el adecuado.")
        
        return {
            "success": False,
            "log": "\n".join(log_lines),
            "epochs": max_epochs,
            "final_w0": w0,
            "final_w1": w1,
            "final_w2": w2,
            "table_type": table_type
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
