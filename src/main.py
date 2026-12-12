from estadisticas import calcular_estadisticas
from exploracion import explorar
from limpieza import limpiar
from resumen import generar_reporte
from visualizer import visualizar


def main():
    print("=== 1/5 EXPLORACION INICIAL ===")
    explorar()

    print("\n=== 2/5 LIMPIEZA Y ENRIQUECIMIENTO ===")
    limpiar()

    print("\n=== 3/5 ESTADISTICAS DE HALLAZGOS ===")
    calcular_estadisticas()

    print("\n=== 4/5 VISUALIZACIONES ===")
    visualizar()

    print("\n=== 5/5 REPORTE EJECUTIVO ===")
    generar_reporte()

    print("\nPipeline completado.")


if __name__ == "__main__":
    main()