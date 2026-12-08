from utils import logger


def row_signature(row):
    return tuple(sorted((k, str(v).strip()) for k, v in row.items()))


def remove_duplicates(df):
    seen = set()
    drop_idx = []
    for i, row in enumerate(df.rows()):
        sig = row_signature(row)
        if sig in seen:
            drop_idx.append(i)
        else:
            seen.add(sig)

    if not drop_idx:
        logger.info("duplicates: не найдено")
        return df

    new = df.drop(drop_idx)
    logger.info(f"duplicates: удалено {len(drop_idx)} строк")
    print(f"удалено {len(drop_idx)} дубликатов")
    return new
