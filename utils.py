STOPWORDS_ES = {
        "de","la","que","el","en","y","a","los","del","se","las","por","un","para","con","no",
        "una","su","al","lo","como","más","pero","sus","le","ya","o","este","sí","porque","esta",
        "entre","cuando","muy","sin","sobre","también","me","hasta","hay","donde","quien","desde",
        "todo","nos","durante","todos","uno","les","ni","contra","otros","ese","eso","ante","ellos",
        "e","esto","mí","antes","algunos","qué","unos","yo","otro","otras","otra","él","tanto","esa",
        "estos","mucho","quienes","nada","muchos","cual","poco","ella","estar","estas","algunas",
        "algo","nosotros","mi","mis","tú","te","ti","tu","tus","ellas","nosotras","vosotros",
        "vosotras","os","mío","mía","míos","mías","tuyo","tuya","tuyos","tuyas","suyo","suya",
        "suyos","suyas","han","pues","nuestra","cada","vez","puede","sólo","lector","tan","sido",
        "etc","esos","tuvo","pueda","fue,","bien","son","sin","todavía","mismo","aún","ser","gran",
        "dos","parte","sino","menos"
    }


def dividir_en_parrafos(texto: str) -> list[str]:
    return [p.strip() for p in texto.split("\n\n") if p.strip()]