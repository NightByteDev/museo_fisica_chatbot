import os
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.naive_bayes import MultinomialNB

from preprocesamiento import limpiar_texto


def entrenar_y_evaluar():
    # 1. Carga de conjuntos independientes (cero filtracion de datos)
    df_train = pd.read_csv("data/dataset_entrenamiento.csv")
    df_test = pd.read_csv("data/dataset_prueba.csv")

    print(f"Registros de entrenamiento: {len(df_train)}")
    print(f"Registros de prueba:        {len(df_test)}\n")

    # 2. Preprocesamiento consistente
    X_train_limpio = df_train["texto"].apply(limpiar_texto)
    y_train = df_train["intencion"]

    X_test_limpio = df_test["texto"].apply(limpiar_texto)
    y_test = df_test["intencion"]

    # 3. Representacion vectorial TF-IDF (unigramas y bigramas)
    # Se ajusta (fit) UNICAMENTE con los datos de entrenamiento
    vectorizador = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    X_train_vec = vectorizador.fit_transform(X_train_limpio)
    X_test_vec = vectorizador.transform(X_test_limpio)

    print(f"Tamano del vocabulario TF-IDF (1-2 gramas): {len(vectorizador.vocabulary_)} caracteristicas\n")

    # 4. Definicion de los dos algoritmos supervisados a comparar
    modelos = {
        "Naive Bayes Multinomial": MultinomialNB(alpha=0.5),
        "Regresion Logistica": LogisticRegression(
            C=2.0,
            max_iter=1000,
            random_state=42,
        ),
    }

    # 5. Validacion cruzada estratificada (5 folds) sobre entrenamiento
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    print("=== VALIDACION CRUZADA (5-FOLD EN ENTRENAMIENTO) ===")
    for nombre, modelo in modelos.items():
        scores = cross_val_score(modelo, X_train_vec, y_train, cv=cv, scoring="f1_macro")
        print(f"{nombre:25s} | F1-macro CV: {scores.mean():.4f} (+/- {scores.std():.4f})")

    # 6. Entrenamiento final y evaluacion sobre dataset_prueba.csv (datos nunca vistos)
    print("\n=== EVALUACION FINAL EN CONJUNTO DE PRUEBA INDEPENDIENTE ===")
    resultados = {}

    for nombre, modelo in modelos.items():
        modelo.fit(X_train_vec, y_train)
        y_pred = modelo.predict(X_test_vec)

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average="macro", zero_division=0)
        rec = recall_score(y_test, y_pred, average="macro", zero_division=0)
        f1 = f1_score(y_test, y_pred, average="macro", zero_division=0)

        resultados[nombre] = {
            "modelo": modelo,
            "y_pred": y_pred,
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_macro": f1,
        }

        print(f"\n--- {nombre} ---")
        print(f"Accuracy:        {acc:.4f}")
        print(f"Precision macro: {prec:.4f}")
        print(f"Recall macro:    {rec:.4f}")
        print(f"F1-score macro:  {f1:.4f}")

    # 7. Seleccion automatica del mejor modelo segun F1-score macro
    mejor_nombre = max(resultados, key=lambda k: resultados[k]["f1_macro"])
    mejor_info = resultados[mejor_nombre]
    mejor_modelo = mejor_info["modelo"]

    print(f"\n>>> MODELO SELECCIONADO: {mejor_nombre} (F1-macro = {mejor_info['f1_macro']:.4f}) <<<\n")
    print("Reporte detallado por intencion (conjunto de prueba):")
    print(classification_report(y_test, mejor_info["y_pred"], zero_division=0))

    # 8. Analisis de errores para documentar en el reporte (Seccion 3.7.7)
    print("=== ERRORES DE CLASIFICACION EN PRUEBA (PARA ANALISIS EN REPORTE) ===")
    errores = 0
    probabilidades = mejor_modelo.predict_proba(X_test_vec)
    clases = mejor_modelo.classes_

    for idx in range(len(df_test)):
        real = y_test.iloc[idx]
        pred = mejor_info["y_pred"][idx]
        if real != pred:
            errores += 1
            confianza = np.max(probabilidades[idx])
            print(f"[Error {errores}] Frase: '{df_test['texto'].iloc[idx]}'")
            print(f"          Real: {real} | Predicho: {pred} (Confianza: {confianza:.2f})\n")

    if errores == 0:
        print("No hubo errores en el conjunto de prueba.")

    # 9. Guardar matriz de confusion como imagen PNG
    os.makedirs("models", exist_ok=True)
    cm = confusion_matrix(y_test, mejor_info["y_pred"], labels=clases)

    plt.figure(figsize=(11, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=clases,
        yticklabels=clases,
    )
    plt.title(f"Matriz de Confusion - {mejor_nombre} (Test Set)")
    plt.xlabel("Intencion Predicha")
    plt.ylabel("Intencion Real")
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig("models/matriz_confusion.png", dpi=150)
    plt.close()
    print("Matriz de confusion guardada en: models/matriz_confusion.png")

    # 10. Serializar modelo ganador y vectorizador TF-IDF
    joblib.dump(mejor_modelo, "models/modelo_intenciones.joblib")
    joblib.dump(vectorizador, "models/vectorizador_tfidf.joblib")
    print("Modelo y vectorizador exportados correctamente en la carpeta 'models/'.")


if __name__ == "__main__":
    entrenar_y_evaluar()