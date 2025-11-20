from models.database import DatabaseManager

def reset_database():
    db = DatabaseManager()
    session = db.get_session()

    # Reset auto-increment counters for all tables
    tables = ['membres', 'tontines', 'cotisations', 'distributions', 'sanctions', 'prets', 'users', 'tontine_cycles', 'tontine_tours']
    for table in tables:
        try:
            # Delete all records
            session.execute(f'DELETE FROM {table}')
            # Reset auto-increment
            session.execute(f'DELETE FROM sqlite_sequence WHERE name="{table}"')
            print(f'Reset {table}')
        except Exception as e:
            print(f'Error resetting {table}: {e}')

    session.commit()
    session.close()
    print('All tables reset successfully')

if __name__ == "__main__":
    reset_database()
