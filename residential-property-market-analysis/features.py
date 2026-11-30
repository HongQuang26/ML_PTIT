def engineer(frame):
    frame = frame.copy()
    frame['house_age'] = (frame['sale_year'] - frame['year_built']).clip(lower=0)
    return frame
