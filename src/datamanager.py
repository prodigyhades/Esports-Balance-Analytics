import duckdb
import pandas as pd
import os

class DataManager:
    def __init__(self, raw_data_path='data/raw/', processed_data_path='data/processed/'):
        self.raw_data_path = raw_data_path
        self.processed_data_path = processed_data_path
        self.con = duckdb.connect(database=':memory:')
        
    def load_raw_data(self):
        """Loads all CSVs from raw path into DuckDB tables."""
        print("Loading raw data...")
        files = [f for f in os.listdir(self.raw_data_path) if f.endswith('.csv')]
        for file in files:
            table_name = file.replace('.csv', '')
            # Handle special names if needed, but default is fine
            if table_name == 'win_loss_methods_round_number':
                table_name = 'win_loss'
            elif table_name == 'eco_rounds':
                table_name = 'eco'
            
            file_path = os.path.join(self.raw_data_path, file)
            self.con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM read_csv_auto('{file_path}')")

    def build_master_table(self, output_filename='master_rounds_table.parquet'):
        """Executes the join logic to build the master table."""
        print("Inferring sides...")
        query_sides = """
        WITH distinct_sides AS (
            SELECT 
                "Match Name", 
                "Map", 
                "Team",
                CASE 
                    WHEN Method = 'Detonated' THEN 'Attack'
                    WHEN Method = 'Defused' THEN 'Defend'
                END as Side
            FROM win_loss
            WHERE "Round Number" <= 12 
              AND Method IN ('Detonated', 'Defused')
        )
        SELECT DISTINCT "Match Name", "Map", "Team", Side
        FROM distinct_sides
        WHERE Side IS NOT NULL
        """
        starting_sides = self.con.execute(query_sides).df()
        self.con.register('starting_sides_df', starting_sides)
        self.con.execute("CREATE OR REPLACE TABLE starting_sides AS SELECT * FROM starting_sides_df")
        
        print("Aggregating team compositions...")
        query_comps = """
        SELECT 
            "Match Name",
            "Map",
            "Team",
            LIST_SORT(LIST(DISTINCT "Agents")) as agents_list
        FROM overview
        GROUP BY 1, 2, 3
        """
        self.con.execute(f"CREATE OR REPLACE TABLE comps AS {query_comps}")
        
        print("Joining tables...")
        query_master = """
        WITH round_winners AS (
            SELECT * FROM win_loss WHERE Outcome = 'Win'
        ),
        round_losers AS (
            SELECT * FROM win_loss WHERE Outcome = 'Loss'
        )
        SELECT 
            w."Tournament",
            w."Stage",
            w."Match Name",
            w."Map",
            w."Round Number",
            w."Method",
            
            w."Team" as winner_team,
            ew."Loadout Value" as winner_loadout_val,
            ew."Type" as winner_buy_type,
            cw.agents_list as winner_agents,
            
            l."Team" as loser_team,
            el."Loadout Value" as loser_loadout_val,
            el."Type" as loser_buy_type,
            cl.agents_list as loser_agents,
            
            CASE 
                WHEN w."Round Number" <= 12 THEN ss.Side
                WHEN w."Round Number" > 12 AND w."Round Number" <= 24 THEN 
                    CASE WHEN ss.Side = 'Attack' THEN 'Defend' ELSE 'Attack' END
                ELSE 'Unknown'
            END as winner_side
            
        FROM round_winners w
        JOIN round_losers l ON w."Match Name" = l."Match Name" 
                            AND w."Map" = l."Map" 
                            AND w."Round Number" = l."Round Number"
        
        LEFT JOIN eco ew ON w."Match Name" = ew."Match Name" 
                         AND w."Map" = ew."Map" 
                         AND w."Round Number" = ew."Round Number" 
                         AND w."Team" = ew."Team"
        LEFT JOIN eco el ON l."Match Name" = el."Match Name" 
                         AND l."Map" = el."Map" 
                         AND l."Round Number" = el."Round Number" 
                         AND l."Team" = el."Team"
                         
        LEFT JOIN comps cw ON w."Match Name" = cw."Match Name" 
                           AND w."Map" = cw."Map" 
                           AND w."Team" = cw."Team"
        LEFT JOIN comps cl ON l."Match Name" = cl."Match Name" 
                           AND l."Map" = cl."Map" 
                           AND l."Team" = cl."Team"
                           
        LEFT JOIN starting_sides ss ON w."Match Name" = ss."Match Name" 
                                    AND w."Map" = ss."Map" 
                                    AND w."Team" = ss."Team"
        """
        
        df_master = self.con.execute(query_master).df()
        
        def get_loser_side(row):
            if row['winner_side'] == 'Attack': return 'Defend'
            if row['winner_side'] == 'Defend': return 'Attack'
            return 'Unknown'
        
        df_master['loser_side'] = df_master.apply(get_loser_side, axis=1)
        
        output_file = os.path.join(self.processed_data_path, output_filename)
        print(f"Saving to {output_file}...")
        df_master.to_parquet(output_file)
        print(f"Done! Shape: {df_master.shape}")
        return df_master

if __name__ == "__main__":
    dm = DataManager()
    dm.load_raw_data()
    dm.build_master_table()
