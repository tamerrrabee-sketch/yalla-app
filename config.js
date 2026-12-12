// Public settings for the Yalla app.
// The Supabase "anon / publishable" key is designed to be public: the database is protected by
// row-level security rules (see supabase/schema.sql). Never put the service_role key here.
window.YALLA_CONFIG = {
  supabaseUrl: 'https://YOUR-PROJECT.supabase.co',
  supabaseAnonKey: 'YOUR-ANON-KEY'
};
