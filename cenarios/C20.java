import java.util.ArrayList;
import java.util.List;

public class C20 {
    static final class Resultado {
        final List<Integer> valores;
        final List<Integer> linhasInvalidas;
        Resultado(List<Integer> valores, List<Integer> linhasInvalidas) {
            this.valores = List.copyOf(valores);
            this.linhasInvalidas = List.copyOf(linhasInvalidas);
        }
        long soma() {
            long total = 0;
            for (int valor : valores) total += valor;
            return total;
        }
    }
    static Resultado importar(List<String> linhas) {
        List<Integer> valores = new ArrayList<>();
        List<Integer> invalidas = new ArrayList<>();
        for (int i = 0; i < linhas.size(); i++) {
            String linha = linhas.get(i).trim();
            if (linha.isEmpty()) continue;
            try {
                int valor = Integer.parseInt(linha);
                if (valor < 0) invalidas.add(i + 1);
                else valores.add(valor);
            } catch (NumberFormatException erro) {
                invalidas.add(i + 1);
            }
        }
        return new Resultado(valores, invalidas);
    }
    public static void main(String[] args) {
        Resultado resultado = importar(List.of("12", "", "abc", "-4", " 8 "));
        System.out.println(resultado.valores);
        System.out.println(resultado.linhasInvalidas);
        System.out.println(resultado.soma());
    }
}
