import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from loaders import (load_dataset, export_calles_motor,
                     export_capacidades, export_dag)

entrada = sys.argv[1] if len(sys.argv) > 1 else str(RAIZ / "data" / "sample")
salida = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "data" / "sample"
salida.mkdir(parents=True, exist_ok=True)

d = load_dataset(entrada)
export_calles_motor(d["edges"], salida / "calles_motor.csv")
export_capacidades(d["edges"], salida / "capacidades.csv")
export_dag(d["nodes"], d["edges"], salida / "dag.csv")
print("Listo:", salida)