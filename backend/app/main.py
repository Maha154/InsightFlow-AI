
from io import BytesIO

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from app.services.cleaning import generate_cleaning_report
app = FastAPI(
    title="InsightFlow AI",
    description="API for automated CSV data profiling",
    version="0.1.0",
)

# Allow our local React frontend to connect later.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to InsightFlow AI!",
        "status": "running",
    }


@app.post("/profile")
async def profile_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file.",
        )

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty.",
            )

        # Basic upload limit to avoid processing oversized files.
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB.",
            )

        df = pd.read_csv(BytesIO(content))

        # Make column names safe to return as JSON keys.
        missing_values = {
            str(column): int(count)
            for column, count in df.isnull().sum().items()
        }

        data_types = {
            str(column): str(dtype)
            for column, dtype in df.dtypes.items()
        }

        numerical_summary = (
            df.describe()
            .round(2)
            .to_dict()
        )

        # Convert NumPy values into JSON-compatible Python values.
        numerical_summary = {
            str(statistic): {
                str(column): (
                    None if pd.isna(value) else float(value)
                )
                for column, value in values.items()
            }
            for statistic, values in numerical_summary.items()
        }

        preview = (
            df.head(5)
            .astype(object)
            .where(pd.notna(df.head(5)), None)
            .to_dict(orient="records")
        )

        return {
            "filename": file.filename,
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1]),
            "column_names": [str(column) for column in df.columns],
            "data_types": data_types,
            "missing_values": missing_values,
            "duplicate_rows": int(df.duplicated().sum()),
            "numerical_summary": numerical_summary,
            "preview": preview,
        }

    except HTTPException:
        raise
    except pd.errors.EmptyDataError:
        raise HTTPException(
            status_code=400,
            detail="The CSV file contains no readable data.",
        )
    except (UnicodeDecodeError, pd.errors.ParserError):
        raise HTTPException(
            status_code=400,
            detail="Could not read this CSV. Check its encoding and format.",
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to process this CSV file.",
        )
    finally:
        await file.close()

@app.post("/cleaning-report")
async def cleaning_report(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file.",
        )

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty.",
            )

        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB.",
            )

        df = pd.read_csv(BytesIO(content))

        report = generate_cleaning_report(df)

        return {
            "filename": file.filename,
            "cleaning_report": report,
        }

    except HTTPException:
        raise
    except pd.errors.EmptyDataError:
        raise HTTPException(
            status_code=400,
            detail="The CSV file contains no readable data.",
        )
    except (UnicodeDecodeError, pd.errors.ParserError):
        raise HTTPException(
            status_code=400,
            detail="Could not read this CSV. Check its encoding and format.",
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to generate the cleaning report.",
        )
    finally:
        await file.close()
