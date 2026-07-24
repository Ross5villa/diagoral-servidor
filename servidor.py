from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import time
import uuid

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

casos = {}

plantillas = {
    "Candidiasis oral": {
        "color": "Blanquecino o blanco-cremoso con zonas eritematosas",
        "ubicacion": "Lengua / paladar / mucosa yugal",
        "forma": "Placa blanquecina extensa, irregular, de aspecto pseudomembranoso, con áreas eritematosas periféricas",
        "interpretacion": "La imagen muestra una placa blanquecina extensa e irregular sobre mucosa oral, con aspecto pseudomembranoso y zonas eritematosas asociadas. Hallazgos compatibles con candidiasis oral como diagnóstico preliminar."
    },
    "Herpes labial": {
        "color": "Rojizo, vesicular o costroso",
        "ubicacion": "Labio o región perioral",
        "forma": "Vesículas agrupadas, erosiones o costras",
        "interpretacion": "La imagen muestra lesiones vesiculares o costrosas compatibles con herpes labial como diagnóstico preliminar."
    },
    "Fibroma / lesión nodular": {
        "color": "Rosado o similar a la mucosa oral",
        "ubicacion": "Mucosa oral, labio, encía o lengua",
        "forma": "Lesión nodular exofítica, única, redondeada, bien delimitada, de superficie lisa y base sésil o pediculada",
        "interpretacion": "La imagen muestra una lesión elevada de aspecto nodular, compatible con fibroma o lesión nodular benigna como diagnóstico preliminar."
    },
    "Úlcera aftosa / traumática": {
        "color": "Blanco-amarillento con halo eritematoso",
        "ubicacion": "Mucosa labial, yugal, lengua, paladar o encía",
        "forma": "Úlcera redondeada u ovalada, superficial, con centro fibrinoso y halo eritematoso",
        "interpretacion": "La imagen muestra una lesión ulcerativa superficial compatible con úlcera aftosa o traumática como diagnóstico preliminar."
    },
    "Leucoplasia oral": {
        "color": "Blanquecino, opaco o queratósico",
        "ubicacion": "Lengua / mucosa yugal / encía / paladar",
        "forma": "Placa blanquecina localizada, irregular, bien delimitada, de aspecto queratósico",
        "interpretacion": "La imagen muestra una placa blanquecina de aspecto queratósico. Hallazgos compatibles con leucoplasia oral como diagnóstico preliminar. Se recomienda evaluación odontológica prioritaria."
    },
    "Línea alba / leucoedema": {
        "color": "Blanquecino lineal",
        "ubicacion": "Mucosa yugal a nivel del plano oclusal",
        "forma": "Línea blanca horizontal o cambio friccional",
        "interpretacion": "La imagen muestra un cambio blanquecino lineal compatible con línea alba o leucoedema como orientación preliminar."
    }
}

@app.get("/")
def inicio():
    return {"mensaje": "Servidor DiagOral activo"}

@app.post("/subir-imagen")
async def subir_imagen(file: UploadFile = File(...)):
    case_id = str(uuid.uuid4())[:8]
    filename = f"{case_id}.jpg"
    path = os.path.join(UPLOAD_DIR, filename)

    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    casos[case_id] = {
        "case_id": case_id,
        "imagen": path,
        "dx": "Pendiente de evaluación",
        "color": "Pendiente",
        "ubicacion": "Pendiente",
        "forma": "Pendiente",
        "interpretacion": "Imagen recibida. Esperando evaluación profesional.",
        "hora": "",
        "estado": "Pendiente"
    }

    return {"case_id": case_id, "mensaje": "Imagen recibida"}

@app.get("/resultado/{case_id}")
def obtener_resultado(case_id: str):
    if case_id not in casos:
        return JSONResponse(status_code=404, content={"error": "Caso no encontrado"})

    caso = casos[case_id]
    return {
        "dx": caso["dx"],
        "color": caso["color"],
        "ubicacion": caso["ubicacion"],
        "forma": caso["forma"],
        "interpretacion": caso["interpretacion"],
        "hora": caso["hora"]
    }

@app.get("/imagen/{case_id}")
def obtener_imagen(case_id: str):
    if case_id not in casos:
        return JSONResponse(status_code=404, content={"error": "Imagen no encontrada"})

    return FileResponse(casos[case_id]["imagen"])

@app.get("/panel", response_class=HTMLResponse)
def panel():
    opciones = "".join([f"<option>{dx}</option>" for dx in plantillas.keys()])

    lista_casos = ""

    for case_id, caso in casos.items():
        lista_casos += f"""
        <div class="caso">
            <h3>Caso: {case_id}</h3>
            <p>Estado: <b>{caso['estado']}</b></p>

            <img src="/imagen/{case_id}" class="imagen">

            <form action="/guardar" method="post">
                <input type="hidden" name="case_id" value="{case_id}">

                <label>Dx preliminar</label>
                <textarea name="dx" placeholder="Escriba el diagnóstico preliminar">{caso['dx']}</textarea>

                <label>Color predominante</label>
                <textarea name="color">{caso['color']}</textarea>

                <label>Ubicación anatómica probable</label>
                <textarea name="ubicacion">{caso['ubicacion']}</textarea>

                <label>Forma clínica</label>
                <textarea name="forma">{caso['forma']}</textarea>

                <label>Interpretación clínica</label>
                <textarea name="interpretacion">{caso['interpretacion']}</textarea>

                <button type="submit">Enviar resultado al celular</button>
            </form>
        </div>
        """

    if lista_casos == "":
        lista_casos = "<div class='vacio'>Aún no hay imágenes recibidas.</div>"

    return f"""
    <html>
    <head>
        <title>Panel profesional DiagOral</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #eef7fb;
                margin: 0;
                padding: 30px;
            }}
            .header {{
                background: linear-gradient(135deg, #0B63CE, #12A89D);
                color: white;
                padding: 25px;
                border-radius: 25px;
                margin-bottom: 25px;
            }}
            .header h1 {{
                margin: 0;
                font-size: 36px;
            }}
            .header p {{
                margin: 8px 0 0 0;
            }}
            .caso {{
                background: white;
                border-radius: 22px;
                padding: 22px;
                margin-bottom: 25px;
                box-shadow: 0 8px 22px rgba(0,0,0,0.12);
            }}
            .imagen {{
                max-width: 420px;
                width: 100%;
                border-radius: 18px;
                margin: 15px 0;
                display: block;
            }}
            label {{
                display: inline-block;
                background: #1664F5;
                color: white;
                padding: 7px 10px;
                border-radius: 8px;
                font-weight: bold;
                margin-top: 12px;
            }}
            textarea, select {{
                width: 100%;
                padding: 12px;
                margin-top: 6px;
                border-radius: 12px;
                border: 1px solid #ccd6e0;
                font-size: 15px;
                box-sizing: border-box;
            }}
            textarea {{
                min-height: 55px;
            }}
            button {{
                margin-top: 18px;
                width: 100%;
                padding: 15px;
                background: #0B63CE;
                color: white;
                border: none;
                border-radius: 15px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
            }}
            .vacio {{
                background: white;
                padding: 25px;
                border-radius: 20px;
                color: #566;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🦷 DiagOral</h1>
            <p>Panel profesional para evaluación preliminar de lesiones bucales</p>
        </div>
        {lista_casos}
    </body>
    </html>
    """

@app.post("/guardar")
def guardar(
    case_id: str = Form(...),
    dx: str = Form(...),
    color: str = Form(...),
    ubicacion: str = Form(...),
    forma: str = Form(...),
    interpretacion: str = Form(...)
):
    if case_id not in casos:
        return HTMLResponse("<h2>Caso no encontrado</h2>")

    casos[case_id]["dx"] = dx
    casos[case_id]["color"] = color
    casos[case_id]["ubicacion"] = ubicacion
    casos[case_id]["forma"] = forma
    casos[case_id]["interpretacion"] = interpretacion + "\\n\\nAdvertencia clínica: resultado orientativo. No reemplaza la evaluación odontológica profesional."
    casos[case_id]["hora"] = time.strftime("%H:%M:%S")
    casos[case_id]["estado"] = "Evaluado"

    return HTMLResponse("""
    <html>
    <head>
        <meta http-equiv="refresh" content="1;url=/panel">
    </head>
    <body style="font-family:Arial; background:#eef7fb; padding:40px;">
        <h2>✅ Resultado enviado al celular</h2>
        <p>Regresando al panel profesional...</p>
    </body>
    </html>
    """)
@app.get("/app", response_class=HTMLResponse)
def app_movil():
    return """
    <html>
    <head>
        <title>DiagOral App</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {
                margin: 0;
                font-family: Arial, sans-serif;
                background: #eef7fb;
                padding: 18px;
            }
            .header {
                background: linear-gradient(135deg, #0B63CE, #12A89D);
                color: white;
                padding: 25px;
                border-radius: 25px;
                margin-bottom: 18px;
                box-shadow: 0 8px 22px rgba(0,0,0,0.15);
            }
            .header h1 {
                margin: 0;
                font-size: 34px;
                font-weight: 900;
            }
            .header p {
                margin-top: 8px;
                font-size: 15px;
            }
            .card {
                background: white;
                border-radius: 22px;
                padding: 20px;
                margin-bottom: 18px;
                box-shadow: 0 8px 20px rgba(0,0,0,0.10);
            }
            .title {
                font-size: 22px;
                font-weight: bold;
                color: #12395B;
                margin-bottom: 8px;
            }
            .text {
                color: #5F6F7D;
                font-size: 14px;
                margin-bottom: 15px;
            }
            input[type=file] {
                width: 100%;
                padding: 14px;
                background: #f0f5fb;
                border-radius: 14px;
                margin-bottom: 15px;
                border: 1px solid #d7e3ee;
                box-sizing: border-box;
            }
            button {
                width: 100%;
                padding: 16px;
                border: none;
                border-radius: 16px;
                font-size: 15px;
                font-weight: bold;
                color: white;
                margin-top: 10px;
            }
            .btn-blue {
                background: #0B63CE;
            }
            .btn-green {
                background: #12A89D;
            }
            .preview {
                width: 100%;
                max-height: 260px;
                object-fit: cover;
                border-radius: 18px;
                margin-top: 12px;
                display: none;
            }
            .result {
                background: #162235;
                color: white;
                border-radius: 22px;
                padding: 20px;
                margin-bottom: 18px;
                box-shadow: 0 8px 20px rgba(0,0,0,0.18);
            }
            .result h2 {
                margin-top: 0;
                font-size: 22px;
            }
            .label {
                display: inline-block;
                background: #1664F5;
                padding: 7px 10px;
                border-radius: 8px;
                font-weight: bold;
                margin-top: 10px;
            }
            .value {
                background: #344155;
                padding: 13px;
                border-radius: 12px;
                margin-top: 6px;
                color: white;
                line-height: 21px;
            }
            .warning {
                background: #FFF7DF;
                color: #6B4D00;
                padding: 15px;
                border-radius: 16px;
                font-weight: bold;
                margin-bottom: 25px;
            }
            #estado {
                color: #12395B;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🦷 DiagOral</h1>
            <p>Apoyo clínico preliminar para lesiones bucales</p>
        </div>

        <div class="card">
            <div class="title">Evaluación clínica visual</div>
            <div class="text">Capture o cargue una imagen intraoral para enviarla al panel profesional.</div>

            <input id="fileInput" type="file" accept="image/*" capture="environment">

            <img id="preview" class="preview">

            <button class="btn-green" onclick="mostrarImagen()">Vista previa</button>
            <button class="btn-blue" onclick="enviarImagen()">Enviar para evaluación</button>

            <p id="estado">Sin imagen enviada.</p>
        </div>

        <div class="result">
            <h2>Resultado preliminar</h2>

            <div class="label">Dx preliminar</div>
            <div class="value" id="dx">Pendiente de evaluación</div>

            <div class="label">Color predominante</div>
            <div class="value" id="color">Pendiente</div>

            <div class="label">Ubicación anatómica probable</div>
            <div class="value" id="ubicacion">Pendiente</div>

            <div class="label">Forma clínica</div>
            <div class="value" id="forma">Pendiente</div>

            <div class="label">Interpretación clínica</div>
            <div class="value" id="interpretacion">Aún no se registra resultado preliminar.</div>

            <div class="label">Hora</div>
            <div class="value" id="hora">Pendiente</div>

            <button class="btn-blue" onclick="actualizarResultado()">Actualizar resultado</button>
        </div>

        <div class="warning">
            Importante: este resultado es orientativo y no reemplaza la evaluación odontológica profesional.
        </div>

        <script>
            let caseId = localStorage.getItem("diagoral_case_id") || null;

            function mostrarImagen() {
                const file = document.getElementById("fileInput").files[0];
                if (!file) {
                    alert("Primero seleccione o capture una imagen.");
                    return;
                }
                const img = document.getElementById("preview");
                img.src = URL.createObjectURL(file);
                img.style.display = "block";
            }

            async function enviarImagen() {
                const file = document.getElementById("fileInput").files[0];

                if (!file) {
                    alert("Primero seleccione o capture una imagen.");
                    return;
                }

                const formData = new FormData();
                formData.append("file", file, "lesion_diagoral.jpg");

                document.getElementById("estado").innerText = "Enviando imagen al panel profesional...";

                try {
                    const response = await fetch("/subir-imagen", {
                        method: "POST",
                        body: formData
                    });

                    const data = await response.json();
                    caseId = data.case_id;
                    localStorage.setItem("diagoral_case_id", caseId);

                    document.getElementById("estado").innerText = "✅ Imagen enviada. Espere la evaluación profesional.";
                } catch (e) {
                    document.getElementById("estado").innerText = "❌ Error al enviar la imagen.";
                }
            }

            async function actualizarResultado() {
                if (!caseId) {
                    alert("Primero debe enviar una imagen.");
                    return;
                }

                try {
                    const response = await fetch("/resultado/" + caseId);
                    const data = await response.json();

                    document.getElementById("dx").innerText = data.dx;
                    document.getElementById("color").innerText = data.color;
                    document.getElementById("ubicacion").innerText = data.ubicacion;
                    document.getElementById("forma").innerText = data.forma;
                    document.getElementById("interpretacion").innerText = data.interpretacion;
                    document.getElementById("hora").innerText = data.hora || "Pendiente";
                } catch (e) {
                    alert("No se pudo actualizar el resultado.");
                }
            }
        </script>
    </body>
    </html>
    """
    