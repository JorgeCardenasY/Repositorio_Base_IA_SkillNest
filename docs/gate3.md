# Informe del Gate 3

Fecha: 2026-12-09
Modo: sin-docker
Huella de la evidencia: 7f876bd8948b
Puntaje: 99.2 de 100 (umbral 60)
Nota: 6.9 (escala 1 a 7; 60 puntos dan 4.0)
Resultado: PROVISIONAL

Motivo: faltan las comprobaciones con Docker: frio, mitigaciones, secretos, stack, ejecucion.

## Criterios

| ID | Criterio | Peso | Puntos | Evidencia |
|----|----------|------|--------|-----------|
| C1 | Problema, requerimientos y arquitectura | 10 | 10.0 | ficha 1/1, decisiones 7/7 |
| C2 | Funcionamiento end-to-end | 25 | 25.0 | demo 7/7 |
| C3 | Integración IA, orquestación y RAG | 15 | 15.0 | ia 69/69 |
| C4 | Backend FastAPI y Docker | 15 | 15.0 | servicio 6/6, api_md 1/1, dockerfile 7/7, compose 7/7 |
| C5 | QA, pruebas y evaluación de calidad | 10 | 10.0 | pytest 313/313, matriz 6/6, parciales 5/5 |
| C6 | Seguridad, riesgos y trazabilidad | 10 | 9.2 | riesgos 6/6, registro 5/6 |
| C7 | Documentación técnica | 5 | 5.0 | readme 8/8, transferencia 6/6 |
| C8 | Demo y defensa técnica | 10 | 10.0 | guion 9/9, demo 7/7, respaldo 1/1 |

## No compensables

| ID | Criterio | Estado |
|----|----------|--------|
| NC-1 | La solución se ejecuta de punta a punta en el entorno contenerizado | cumple con evidencia parcial (faltan frio, stack, ejecucion) |
| NC-2 | El servicio expone endpoints funcionales y validados | cumple |
| NC-3 | La demo se ejecuta en vivo sobre la solución construida, no grabada | lo confirma el evaluador |
| NC-4 | Sin credenciales ni datos reales en el repositorio ni en el corpus | sin comprobar en este modo: secretos |

## Lo que confirma el evaluador

| ID | Qué confirma |
|----|--------------|
| NC-3 | Que la demostración corra en vivo, en la defensa. |
| NC-4 | Que los datos del corpus sean simulados. |

## Entregables

| Entregable | Archivos | Estado |
|------------|----------|--------|
| Código y contenedor | Dockerfile, compose.yaml, servicio/main.py | completo |
| README técnico | README.md | completo |
| Matrices de prueba y riesgo | docs/matriz_pruebas.md, docs/matriz_riesgos.md | completo |
| Demo en vivo | ensayo_demo.py, docs/demo_respaldo.md | completo |
| Presentación ejecutiva | docs/defensa.md | completo |

## Lo que este informe no demuestra

- Que la presentación se haya construido: solo se mide el guion.
- Que el tiempo de la demo sea el de una persona real: es una estimación con 130 palabras por minuto.
- Que los criterios no compensables sean los definitivos: son una propuesta del equipo de diseño instruccional que el validador debe confirmar.
- Lo que solo confirma el evaluador (ver la sección anterior).
- Lo que viva en los contenedores, si el modo fue sin Docker.
