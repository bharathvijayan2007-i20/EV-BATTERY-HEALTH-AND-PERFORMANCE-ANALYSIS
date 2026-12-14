
# System architecture

```text
NASA .mat / other CSV
        |
        v
NASA converter (optional) ---> processed CSV
        |                           |
        +---------------------------+
                                    v
                         data_loader.py
                                    |
                                    v
                      battery_calculations.py
                                    |
                         degradation_analysis.py
                                    |
                                    v
                       visualization.py
                                    |
                                    v
                           Streamlit app
```

The `src` package contains reusable data and calculation logic. `app.py` provides the user interface. The notebook supports exploratory learning. Unit tests validate selected calculations.
