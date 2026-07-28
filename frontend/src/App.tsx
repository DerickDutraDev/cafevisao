function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-6xl font-bold text-green-800 mb-4">
          CaféVisão
        </h1>
        <p className="text-xl text-green-600 mb-8">
          Diagnóstico de folhas de café por visão computacional
        </p>
        <div className="bg-white rounded-lg shadow-lg p-8 max-w-md mx-auto">
          <p className="text-gray-700 mb-4">
            Ambiente Docker funcionando!
          </p>
          <p className="text-sm text-gray-500">
            Backend: <a href="http://localhost:8000/docs" className="text-green-600 hover:underline">http://localhost:8000/docs</a>
          </p>
          <p className="text-sm text-gray-500">
            Supabase: <a href="http://localhost:3000" className="text-green-600 hover:underline">http://localhost:3000</a>
          </p>
        </div>
      </div>
    </div>
  )
}

export default App
